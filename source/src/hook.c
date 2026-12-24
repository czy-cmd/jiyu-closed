// jyhook.dll - injected into StudentMain.exe (x86)
// Feasibility prototype: IAT hooking for capture freeze + control block.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <tlhelp32.h>

#define SHM_NAME "Local\\JY_TK_SHM_V1"
#define SHM_MAGIC 0x4B544A59 /* 'JYTK' */

typedef struct {
    DWORD magic;
    volatile LONG armed;       /* 1 = freeze capture + block control */
    volatile LONG flag_bcast;  /* reserved for later */
    volatile LONG flag_aux;
    volatile LONG dll_status;
} Shm;

static HINSTANCE g_self = NULL;
static HMODULE   g_selfMod = NULL;
static volatile LONG g_stop = 0;
static volatile LONG g_threadsLeft = 2;
typedef struct { ULONG_PTR* slot; ULONG_PTR orig; } SlotFix;
static SlotFix g_fix[1024];
static int g_fixCount = 0;
static Shm*      g_shm = NULL;
static volatile LONG g_armed = 0;

static HDC     g_frozenDC = NULL;
static HBITMAP g_frozenBmp = NULL;
static int     g_frozenW = 0, g_frozenH = 0;
static SRWLOCK g_lock = SRWLOCK_INIT;
static SRWLOCK g_dcLock = SRWLOCK_INIT;
static HDC     g_screenDcs[128];
static int     g_screenDcCount = 0;

/* real function pointers */
static BOOL  (WINAPI *oBitBlt)(HDC, int, int, int, int, HDC, int, int, DWORD) = NULL;
static BOOL  (WINAPI *oStretchBlt)(HDC, int, int, int, int, HDC, int, int, int, int, DWORD) = NULL;
static HDC   (WINAPI *oGetDC)(HWND) = NULL;
static HDC   (WINAPI *oGetWindowDC)(HWND) = NULL;
static int   (WINAPI *oReleaseDC)(HWND, HDC) = NULL;
static UINT  (WINAPI *oSendInput)(UINT, LPINPUT, int) = NULL;
static VOID  (WINAPI *okeybd_event)(BYTE, BYTE, DWORD, ULONG_PTR) = NULL;
static VOID  (WINAPI *omouse_event)(DWORD, DWORD, DWORD, DWORD, ULONG_PTR) = NULL;
static BOOL  (WINAPI *oBlockInput)(BOOL) = NULL;
static HHOOK (WINAPI *oSetWindowsHookExA)(int, HOOKPROC, HINSTANCE, DWORD) = NULL;
static HHOOK (WINAPI *oSetWindowsHookExW)(int, HOOKPROC, HINSTANCE, DWORD) = NULL;
static BOOL  (WINAPI *oClipCursor)(const RECT*) = NULL;
static BOOL  (WINAPI *oExitWindowsEx)(UINT, DWORD) = NULL;
static BOOL  (WINAPI *oLockWorkStation)(void) = NULL;
static BOOL  (WINAPI *oSwitchDesktop)(HDESK) = NULL;
static BOOL  (WINAPI *oShowWindow)(HWND, int) = NULL;
static HWND  (WINAPI *oCreateWindowExW)(DWORD, LPCWSTR, LPCWSTR, DWORD, int, int, int, int, HWND, HMENU, HINSTANCE, LPVOID) = NULL;
static HWND  (WINAPI *oCreateWindowExA)(DWORD, LPCSTR, LPCSTR, DWORD, int, int, int, int, HWND, HMENU, HINSTANCE, LPVOID) = NULL;
static BOOL  (WINAPI *oShowWindowAsync)(HWND, int) = NULL;
static BOOL  (WINAPI *oCreateProcessW)(LPCWSTR, LPWSTR, void*, void*, BOOL, DWORD, void*, LPCWSTR, LPSTARTUPINFOW, LPPROCESS_INFORMATION) = NULL;
static HRESULT (WINAPI *oD3D11CreateDevice)(void*, int, void*, const void*, UINT, UINT, void**, void*, void**) = NULL;

/* ---------- screen DC tracking ---------- */
static void dc_add(HDC h) {
    if (!h) return;
    AcquireSRWLockExclusive(&g_dcLock);
    for (int i = 0; i < g_screenDcCount; i++) if (g_screenDcs[i] == h) { ReleaseSRWLockExclusive(&g_dcLock); return; }
    if (g_screenDcCount < 128) g_screenDcs[g_screenDcCount++] = h;
    ReleaseSRWLockExclusive(&g_dcLock);
}
static int dc_is_screen(HDC h) {
    int found = 0;
    if (!h) return 0;
    AcquireSRWLockShared(&g_dcLock);
    for (int i = 0; i < g_screenDcCount; i++) if (g_screenDcs[i] == h) { found = 1; break; }
    ReleaseSRWLockShared(&g_dcLock);
    return found;
}
static void dc_remove(HDC h) {
    AcquireSRWLockExclusive(&g_dcLock);
    for (int i = 0; i < g_screenDcCount; i++) if (g_screenDcs[i] == h) { g_screenDcs[i] = g_screenDcs[--g_screenDcCount]; break; }
    ReleaseSRWLockExclusive(&g_dcLock);
}

/* ---------- frozen frame ---------- */
static void capture_frozen(void) {
    int w = GetSystemMetrics(SM_CXSCREEN);
    int h = GetSystemMetrics(SM_CYSCREEN);
    if (w <= 0 || h <= 0) return;
    HDC sc = oGetDC ? oGetDC(NULL) : GetDC(NULL);
    if (!sc) return;
    HDC dc = CreateCompatibleDC(NULL);
    HBITMAP bmp = CreateCompatibleBitmap(sc, w, h);
    if (dc && bmp) {
        HGDIOBJ old = SelectObject(dc, bmp);
        if (oBitBlt) oBitBlt(dc, 0, 0, w, h, sc, 0, 0, SRCCOPY);
        else BitBlt(dc, 0, 0, w, h, sc, 0, 0, SRCCOPY);
        SelectObject(dc, old);
        if (g_frozenDC) DeleteDC(g_frozenDC);
        if (g_frozenBmp) DeleteObject(g_frozenBmp);
        g_frozenDC = dc;
        g_frozenBmp = bmp;
        g_frozenW = w;
        g_frozenH = h;
        ReleaseDC(NULL, sc);
        return;
    }
    if (bmp) DeleteObject(bmp);
    if (dc) DeleteDC(dc);
    ReleaseDC(NULL, sc);
}

/* ---------- teacher window handling (minimize / hide all teacher windows) ---------- */
static volatile LONG g_showTeacher = 0;
static HWND g_baseWnd[512];
static int  g_baseCount = 0;
static HWND g_hiddenWnd[256];
static int  g_hiddenCount = 0;

static void add_hidden_wnd(HWND h) {
    for (int i = 0; i < g_hiddenCount; i++) if (g_hiddenWnd[i] == h) return;
    if (g_hiddenCount < 256) g_hiddenWnd[g_hiddenCount++] = h;
}
static int is_big_size(int w, int h) {
    int sw = GetSystemMetrics(SM_CXSCREEN), sh = GetSystemMetrics(SM_CYSCREEN);
    if (w <= 0 || h <= 0 || sw <= 0 || sh <= 0) return 0;
    return (w >= sw * 6 / 10 && h >= sh * 6 / 10);
}
static int is_big_window(HWND h) {
    RECT r;
    if (!GetWindowRect(h, &r)) return 0;
    return is_big_size(r.right - r.left, r.bottom - r.top);
}
static int is_base_wnd(HWND h) {
    for (int i = 0; i < g_baseCount; i++) if (g_baseWnd[i] == h) return 1;
    return 0;
}
static BOOL CALLBACK enum_base_cb(HWND h, LPARAM lp) {
    (void)lp;
    /* pre-existing normal windows are kept; pre-existing fullscreen ones are NOT protected */
    if (h && !is_big_window(h) && g_baseCount < 512) g_baseWnd[g_baseCount++] = h;
    return TRUE;
}
static void snapshot_base_wnds(void) {
    if (g_baseCount == 0) EnumWindows(enum_base_cb, 0);
}
static int is_teacher_wnd(HWND h) {
    if (!h || !IsWindow(h)) return 0;
    if (is_base_wnd(h)) return 0;
    if (GetWindow(h, GW_OWNER) != NULL) return 0;
    return 1; /* any newly created/owned-by-none top-level window counts */
}
static void restore_hidden_wnds(void) {
    for (int i = 0; i < g_hiddenCount; i++) {
        HWND h = g_hiddenWnd[i];
        if (IsWindow(h)) {
            if (oShowWindowAsync) {
                oShowWindowAsync(h, IsIconic(h) ? SW_RESTORE : SW_SHOWNORMAL);
            } else {
                ShowWindow(h, IsIconic(h) ? SW_RESTORE : SW_SHOWNORMAL);
            }
        }
    }
}
static void rehide_teacher_wnds(void) {
    for (int i = 0; i < g_hiddenCount; i++) {
        HWND h = g_hiddenWnd[i];
        if (IsWindow(h) && IsWindowVisible(h) && !IsIconic(h)) {
            if (oShowWindowAsync) oShowWindowAsync(h, SW_MINIMIZE);
        }
    }
}

/* ---------- detours ---------- */
static HDC WINAPI hk_GetDC(HWND hwnd) {
    HDC h = oGetDC(hwnd);
    if (hwnd == NULL || hwnd == GetDesktopWindow()) dc_add(h);
    return h;
}
static HDC WINAPI hk_GetWindowDC(HWND hwnd) {
    HDC h = oGetWindowDC(hwnd);
    if (hwnd == NULL || hwnd == GetDesktopWindow()) dc_add(h);
    return h;
}
static int WINAPI hk_ReleaseDC(HWND hwnd, HDC hdc) {
    dc_remove(hdc);
    return oReleaseDC(hwnd, hdc);
}
static BOOL WINAPI hk_BitBlt(HDC hd, int x, int y, int w, int h, HDC hs, int sx, int sy, DWORD rop) {
    if (g_armed && dc_is_screen(hs)) {
        if (!g_frozenDC) { AcquireSRWLockExclusive(&g_lock); if (!g_frozenDC) capture_frozen(); ReleaseSRWLockExclusive(&g_lock); }
        if (g_frozenDC) {
            int fx = sx, fy = sy;
            if (fx < 0) fx = 0;
            if (fy < 0) fy = 0;
            if (fx + w > g_frozenW) w = g_frozenW - fx;
            if (fy + h > g_frozenH) h = g_frozenH - fy;
            if (w <= 0 || h <= 0) return TRUE;
            return oBitBlt(hd, x, y, w, h, g_frozenDC, fx, fy, rop);
        }
    }
    return oBitBlt(hd, x, y, w, h, hs, sx, sy, rop);
}
static BOOL WINAPI hk_StretchBlt(HDC hd, int x, int y, int w, int h, HDC hs, int sx, int sy, int sw, int sh, DWORD rop) {
    if (g_armed && dc_is_screen(hs)) {
        if (!g_frozenDC) { AcquireSRWLockExclusive(&g_lock); if (!g_frozenDC) capture_frozen(); ReleaseSRWLockExclusive(&g_lock); }
        if (g_frozenDC) return oStretchBlt(hd, x, y, w, h, g_frozenDC, sx, sy, sw, sh, rop);
    }
    return oStretchBlt(hd, x, y, w, h, hs, sx, sy, sw, sh, rop);
}
static UINT WINAPI hk_SendInput(UINT n, LPINPUT in, int cb) {
    if (g_armed) return 0;
    return oSendInput(n, in, cb);
}
static VOID WINAPI hk_keybd_event(BYTE vk, BYTE sc, DWORD fl, ULONG_PTR ex) {
    if (g_armed) return;
    okeybd_event(vk, sc, fl, ex);
}
static VOID WINAPI hk_mouse_event(DWORD f, DWORD dx, DWORD dy, DWORD d, ULONG_PTR ex) {
    if (g_armed) return;
    omouse_event(f, dx, dy, d, ex);
}
static BOOL WINAPI hk_BlockInput(BOOL b) {
    if (g_armed) return TRUE;
    return oBlockInput(b);
}
static HHOOK WINAPI hk_SetWindowsHookExA(int id, HOOKPROC p, HINSTANCE m, DWORD t) {
    if (g_armed && (id == WH_KEYBOARD_LL || id == WH_MOUSE_LL || id == WH_JOURNALRECORD || id == WH_JOURNALPLAYBACK)) return NULL;
    return oSetWindowsHookExA(id, p, m, t);
}
static HHOOK WINAPI hk_SetWindowsHookExW(int id, HOOKPROC p, HINSTANCE m, DWORD t) {
    if (g_armed && (id == WH_KEYBOARD_LL || id == WH_MOUSE_LL || id == WH_JOURNALRECORD || id == WH_JOURNALPLAYBACK)) return NULL;
    return oSetWindowsHookExW(id, p, m, t);
}
static BOOL WINAPI hk_ClipCursor(const RECT* r) {
    if (g_armed) return TRUE;
    return oClipCursor(r);
}
static BOOL WINAPI hk_ExitWindowsEx(UINT f, DWORD r) {
    if (g_armed) return TRUE;
    return oExitWindowsEx(f, r);
}
static BOOL WINAPI hk_LockWorkStation(void) {
    if (g_armed) return TRUE;
    return oLockWorkStation();
}
static BOOL WINAPI hk_SwitchDesktop(HDESK d) {
    if (g_armed) return TRUE;
    return oSwitchDesktop(d);
}
static BOOL has_dispcap(const wchar_t* s) {
    if (!s) return 0;
    wchar_t low[520];
    int i = 0;
    for (; s[i] && i < 519; i++) low[i] = (wchar_t)(s[i] >= L'A' && s[i] <= L'Z' ? s[i] + 32 : s[i]);
    low[i] = 0;
    return wcsstr(low, L"dispcaphelper") != NULL;
}
static BOOL WINAPI hk_ShowWindow(HWND h, int cmd) {
    if (g_armed && !g_showTeacher && cmd != SW_HIDE && cmd != SW_MINIMIZE && is_teacher_wnd(h)) {
        add_hidden_wnd(h);
        return oShowWindow(h, SW_MINIMIZE);
    }
    return oShowWindow(h, cmd);
}
static BOOL WINAPI hk_ShowWindowAsync(HWND h, int cmd) {
    if (g_armed && !g_showTeacher && cmd != SW_HIDE && cmd != SW_MINIMIZE && is_teacher_wnd(h)) {
        add_hidden_wnd(h);
        return oShowWindowAsync(h, SW_MINIMIZE);
    }
    return oShowWindowAsync(h, cmd);
}
/* every newly created visible top-level window of the managed app is born hidden */
static HWND WINAPI hk_CreateWindowExW(DWORD ex, LPCWSTR cls, LPCWSTR title, DWORD style, int x, int y, int w, int h, HWND parent, HMENU menu, HINSTANCE inst, LPVOID param) {
    int blocked = 0;
    if (g_armed && !g_showTeacher && parent == NULL && (style & WS_VISIBLE)) {
        style &= ~WS_VISIBLE;
        blocked = 1;
    }
    HWND hw = oCreateWindowExW(ex, cls, title, style, x, y, w, h, parent, menu, inst, param);
    if (blocked && hw) add_hidden_wnd(hw);
    return hw;
}
static HWND WINAPI hk_CreateWindowExA(DWORD ex, LPCSTR cls, LPCSTR title, DWORD style, int x, int y, int w, int h, HWND parent, HMENU menu, HINSTANCE inst, LPVOID param) {
    int blocked = 0;
    if (g_armed && !g_showTeacher && parent == NULL && (style & WS_VISIBLE)) {
        style &= ~WS_VISIBLE;
        blocked = 1;
    }
    HWND hw = oCreateWindowExA(ex, cls, title, style, x, y, w, h, parent, menu, inst, param);
    if (blocked && hw) add_hidden_wnd(hw);
    return hw;
}
static BOOL WINAPI hk_CreateProcessW(LPCWSTR app, LPWSTR cmd, void* pa, void* ta, BOOL inh, DWORD fl, void* env, LPCWSTR dir, LPSTARTUPINFOW si, LPPROCESS_INFORMATION pi) {
    /* never block helper processes: killing/blocking them would make turning broadcast back on impossible */
    return oCreateProcessW(app, cmd, pa, ta, inh, fl, env, dir, si, pi);
}
static HRESULT WINAPI hk_D3D11CreateDevice(void* a, int dt, void* sw, const void* fls, UINT nfl, UINT sdk, void** dev, void* fl, void** ctx) {
    if (g_armed) return (HRESULT)0x80004005;
    return oD3D11CreateDevice(a, dt, sw, fls, nfl, sdk, dev, fl, ctx);
}

/* ---------- IAT patching ---------- */
typedef struct { const char* name; FARPROC det; } Det;
static const Det g_dets[] = {
    { "BitBlt", (FARPROC)hk_BitBlt },
    { "StretchBlt", (FARPROC)hk_StretchBlt },
    { "GetDC", (FARPROC)hk_GetDC },
    { "GetWindowDC", (FARPROC)hk_GetWindowDC },
    { "ReleaseDC", (FARPROC)hk_ReleaseDC },
    { "SendInput", (FARPROC)hk_SendInput },
    { "keybd_event", (FARPROC)hk_keybd_event },
    { "mouse_event", (FARPROC)hk_mouse_event },
    { "BlockInput", (FARPROC)hk_BlockInput },
    { "SetWindowsHookExA", (FARPROC)hk_SetWindowsHookExA },
    { "SetWindowsHookExW", (FARPROC)hk_SetWindowsHookExW },
    { "ClipCursor", (FARPROC)hk_ClipCursor },
    { "ExitWindowsEx", (FARPROC)hk_ExitWindowsEx },
    { "LockWorkStation", (FARPROC)hk_LockWorkStation },
    { "SwitchDesktop", (FARPROC)hk_SwitchDesktop },
    { "ShowWindow", (FARPROC)hk_ShowWindow },
    { "CreateWindowExW", (FARPROC)hk_CreateWindowExW },
    { "CreateWindowExA", (FARPROC)hk_CreateWindowExA },
    { "ShowWindowAsync", (FARPROC)hk_ShowWindowAsync },
    { "CreateProcessW", (FARPROC)hk_CreateProcessW },
    { "D3D11CreateDevice", (FARPROC)hk_D3D11CreateDevice },
};

static FARPROC find_det(const char* name) {
    for (int i = 0; i < (int)(sizeof(g_dets) / sizeof(g_dets[0])); i++)
        if (strcmp(g_dets[i].name, name) == 0) return g_dets[i].det;
    return NULL;
}

static void patch_module(HMODULE h) {
    if (!h || h == g_selfMod) return;
    BYTE* base = (BYTE*)h;
    IMAGE_DOS_HEADER* dos = (IMAGE_DOS_HEADER*)base;
    if (dos->e_magic != IMAGE_DOS_SIGNATURE) return;
    IMAGE_NT_HEADERS* nt = (IMAGE_NT_HEADERS*)(base + dos->e_lfanew);
    if (nt->Signature != IMAGE_NT_SIGNATURE) return;
    DWORD impRva = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress;
    if (!impRva) return;
    IMAGE_IMPORT_DESCRIPTOR* imp = (IMAGE_IMPORT_DESCRIPTOR*)(base + impRva);
    for (; imp->Name; imp++) {
        IMAGE_THUNK_DATA* orig = (IMAGE_THUNK_DATA*)(base + (imp->OriginalFirstThunk ? imp->OriginalFirstThunk : imp->FirstThunk));
        IMAGE_THUNK_DATA* iat = (IMAGE_THUNK_DATA*)(base + imp->FirstThunk);
        for (int i = 0; orig[i].u1.AddressOfData; i++) {
            if (orig[i].u1.Ordinal & IMAGE_ORDINAL_FLAG32) continue;
            IMAGE_IMPORT_BY_NAME* ibn = (IMAGE_IMPORT_BY_NAME*)(base + orig[i].u1.AddressOfData);
            FARPROC det = find_det((const char*)ibn->Name);
            if (!det) continue;
            if ((FARPROC)iat[i].u1.Function == det) continue;
            /* capture original */
            FARPROC cur = (FARPROC)iat[i].u1.Function;
            if (!oBitBlt && strcmp((const char*)ibn->Name, "BitBlt") == 0) oBitBlt = (void*)cur;
            else if (!oStretchBlt && strcmp((const char*)ibn->Name, "StretchBlt") == 0) oStretchBlt = (void*)cur;
            else if (!oGetDC && strcmp((const char*)ibn->Name, "GetDC") == 0) oGetDC = (void*)cur;
            else if (!oGetWindowDC && strcmp((const char*)ibn->Name, "GetWindowDC") == 0) oGetWindowDC = (void*)cur;
            else if (!oReleaseDC && strcmp((const char*)ibn->Name, "ReleaseDC") == 0) oReleaseDC = (void*)cur;
            else if (!oSendInput && strcmp((const char*)ibn->Name, "SendInput") == 0) oSendInput = (void*)cur;
            else if (!okeybd_event && strcmp((const char*)ibn->Name, "keybd_event") == 0) okeybd_event = (void*)cur;
            else if (!omouse_event && strcmp((const char*)ibn->Name, "mouse_event") == 0) omouse_event = (void*)cur;
            else if (!oBlockInput && strcmp((const char*)ibn->Name, "BlockInput") == 0) oBlockInput = (void*)cur;
            else if (!oSetWindowsHookExA && strcmp((const char*)ibn->Name, "SetWindowsHookExA") == 0) oSetWindowsHookExA = (void*)cur;
            else if (!oSetWindowsHookExW && strcmp((const char*)ibn->Name, "SetWindowsHookExW") == 0) oSetWindowsHookExW = (void*)cur;
            else if (!oClipCursor && strcmp((const char*)ibn->Name, "ClipCursor") == 0) oClipCursor = (void*)cur;
            else if (!oExitWindowsEx && strcmp((const char*)ibn->Name, "ExitWindowsEx") == 0) oExitWindowsEx = (void*)cur;
            else if (!oLockWorkStation && strcmp((const char*)ibn->Name, "LockWorkStation") == 0) oLockWorkStation = (void*)cur;
            else if (!oSwitchDesktop && strcmp((const char*)ibn->Name, "SwitchDesktop") == 0) oSwitchDesktop = (void*)cur;
            else if (!oCreateProcessW && strcmp((const char*)ibn->Name, "CreateProcessW") == 0) oCreateProcessW = (void*)cur;
            else if (!oShowWindow && strcmp((const char*)ibn->Name, "ShowWindow") == 0) oShowWindow = (void*)cur;
            else if (!oCreateWindowExW && strcmp((const char*)ibn->Name, "CreateWindowExW") == 0) oCreateWindowExW = (void*)cur;
            else if (!oCreateWindowExA && strcmp((const char*)ibn->Name, "CreateWindowExA") == 0) oCreateWindowExA = (void*)cur;
            else if (!oShowWindowAsync && strcmp((const char*)ibn->Name, "ShowWindowAsync") == 0) oShowWindowAsync = (void*)cur;
            else if (!oD3D11CreateDevice && strcmp((const char*)ibn->Name, "D3D11CreateDevice") == 0) oD3D11CreateDevice = (void*)cur;
            DWORD oldp = 0;
            if (VirtualProtect(&iat[i].u1.Function, sizeof(void*), PAGE_READWRITE, &oldp)) {
                if (g_fixCount < 1024) { g_fix[g_fixCount].slot = &iat[i].u1.Function; g_fix[g_fixCount].orig = (ULONG_PTR)cur; g_fixCount++; }
                iat[i].u1.Function = (ULONG_PTR)det;
                VirtualProtect(&iat[i].u1.Function, sizeof(void*), oldp, &oldp);
            }
        }
    }
}

static void resolve_sys_orig(void) {
    HMODULE k = GetModuleHandleA("kernel32.dll");
    HMODULE u = GetModuleHandleA("user32.dll");
    HMODULE g = GetModuleHandleA("gdi32.dll");
    if (!oBitBlt && g) oBitBlt = (void*)GetProcAddress(g, "BitBlt");
    if (!oStretchBlt && g) oStretchBlt = (void*)GetProcAddress(g, "StretchBlt");
    if (!oGetDC && u) oGetDC = (void*)GetProcAddress(u, "GetDC");
    if (!oGetWindowDC && u) oGetWindowDC = (void*)GetProcAddress(u, "GetWindowDC");
    if (!oReleaseDC && u) oReleaseDC = (void*)GetProcAddress(u, "ReleaseDC");
    if (!oSendInput && u) oSendInput = (void*)GetProcAddress(u, "SendInput");
    if (!okeybd_event && u) okeybd_event = (void*)GetProcAddress(u, "keybd_event");
    if (!omouse_event && u) omouse_event = (void*)GetProcAddress(u, "mouse_event");
    if (!oBlockInput && u) oBlockInput = (void*)GetProcAddress(u, "BlockInput");
    if (!oSetWindowsHookExA && u) oSetWindowsHookExA = (void*)GetProcAddress(u, "SetWindowsHookExA");
    if (!oSetWindowsHookExW && u) oSetWindowsHookExW = (void*)GetProcAddress(u, "SetWindowsHookExW");
    if (!oClipCursor && u) oClipCursor = (void*)GetProcAddress(u, "ClipCursor");
    if (!oExitWindowsEx && u) oExitWindowsEx = (void*)GetProcAddress(u, "ExitWindowsEx");
    if (!oLockWorkStation && u) oLockWorkStation = (void*)GetProcAddress(u, "LockWorkStation");
    if (!oSwitchDesktop && u) oSwitchDesktop = (void*)GetProcAddress(u, "SwitchDesktop");
    if (!oCreateProcessW && k) oCreateProcessW = (void*)GetProcAddress(k, "CreateProcessW");
    if (!oShowWindow && u) oShowWindow = (void*)GetProcAddress(u, "ShowWindow");
    if (!oCreateWindowExW && u) oCreateWindowExW = (void*)GetProcAddress(u, "CreateWindowExW");
    if (!oCreateWindowExA && u) oCreateWindowExA = (void*)GetProcAddress(u, "CreateWindowExA");
    if (!oShowWindowAsync && u) oShowWindowAsync = (void*)GetProcAddress(u, "ShowWindowAsync");
}

static void scan_once(void) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, GetCurrentProcessId());
    if (snap == INVALID_HANDLE_VALUE) return;
    MODULEENTRY32W me;
    me.dwSize = sizeof(me);
    if (Module32FirstW(snap, &me)) {
        do { patch_module((HMODULE)me.modBaseAddr); } while (Module32NextW(snap, &me));
    }
    CloseHandle(snap);
}

static DWORD WINAPI scan_thread(LPVOID p) {
    (void)p;
    resolve_sys_orig();
    while (!g_stop) {
        scan_once();
        for (int i = 0; i < 8 && !g_stop; i++) Sleep(100);
    }
    InterlockedDecrement(&g_threadsLeft);
    return 0;
}

static DWORD WINAPI ctrl_thread(LPVOID p) {
    (void)p;
    HANDLE hMap = NULL;
    for (int i = 0; i < 150 && !hMap; i++) {
        hMap = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, SHM_NAME);
        if (!hMap) Sleep(200);
    }
    if (!hMap) return 0;
    Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
    if (!s) { CloseHandle(hMap); InterlockedDecrement(&g_threadsLeft); return 0; }
    g_shm = s;
    if (s->magic != SHM_MAGIC) s->magic = SHM_MAGIC;
    snapshot_base_wnds();
    s->dll_status = 1;
    while (!g_stop) {
        LONG a = s->armed;
        LONG st = s->flag_bcast;
        if (a && !g_armed) {
            AcquireSRWLockExclusive(&g_lock);
            if (!g_frozenDC) capture_frozen();
            ReleaseSRWLockExclusive(&g_lock);
            InterlockedExchange(&g_armed, 1);
        } else if (!a && g_armed) {
            InterlockedExchange(&g_armed, 0);
        }
        if (st && !g_showTeacher) {
            InterlockedExchange(&g_showTeacher, 1);
            restore_hidden_wnds();
        } else if (!st && g_showTeacher) {
            InterlockedExchange(&g_showTeacher, 0);
            rehide_teacher_wnds();
        }
        s->dll_status = 2;
        Sleep(30);
    }
    InterlockedExchange(&g_armed, 0);
    s->armed = 0;
    s->dll_status = 0;
    InterlockedDecrement(&g_threadsLeft);
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = h;
        g_selfMod = NULL;
        GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, (LPCWSTR)&DllMain, &g_selfMod);
        DisableThreadLibraryCalls(h);
        /* our own module's GetDC etc must stay real; ensure originals resolved before patching */
        resolve_sys_orig();
        HANDLE t1 = CreateThread(NULL, 0, scan_thread, NULL, 0, NULL);
        if (t1) CloseHandle(t1);
        HANDLE t2 = CreateThread(NULL, 0, ctrl_thread, NULL, 0, NULL);
        if (t2) CloseHandle(t2);
    }
    return TRUE;
}

__declspec(dllexport) int jyhook_version(void) { return 1; }

/* called from remote thread before FreeLibrary: restore IAT and stop worker threads */
__declspec(dllexport) int jyhook_shutdown(void) {
    InterlockedExchange(&g_stop, 1);
    InterlockedExchange(&g_armed, 0);
    for (int i = 0; i < g_fixCount; i++) {
        DWORD oldp = 0;
        if (VirtualProtect(g_fix[i].slot, sizeof(void*), PAGE_READWRITE, &oldp)) {
            *g_fix[i].slot = g_fix[i].orig;
            VirtualProtect(g_fix[i].slot, sizeof(void*), oldp, &oldp);
        }
    }
    for (int i = 0; i < 300 && g_threadsLeft > 0; i++) Sleep(10);
    if (g_frozenDC) { DeleteDC(g_frozenDC); g_frozenDC = NULL; }
    if (g_frozenBmp) { DeleteObject(g_frozenBmp); g_frozenBmp = NULL; }
    return (int)g_threadsLeft;
}
