// testcap.c - simulated "student client" for local feasibility testing (x86)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>

static volatile int g_color = 0;
static const COLORREF g_colors[] = { RGB(200,30,30), RGB(30,200,30), RGB(30,30,200), RGB(220,220,30), RGB(200,30,200) };

static LRESULT CALLBACK WndProc(HWND h, UINT m, WPARAM w, LPARAM l) {
    if (m == WM_PAINT) {
        PAINTSTRUCT ps;
        HDC dc = BeginPaint(h, &ps);
        HBRUSH br = CreateSolidBrush(g_colors[g_color % 5]);
        FillRect(dc, &ps.rcPaint, br);
        DeleteObject(br);
        EndPaint(h, &ps);
        return 0;
    }
    return DefWindowProcA(h, m, w, l);
}

static unsigned int capture_hash(void) {
    int w = GetSystemMetrics(SM_CXSCREEN), h = GetSystemMetrics(SM_CYSCREEN);
    if (w > 480) w = 480;
    if (h > 360) h = 360;
    HDC sc = GetDC(NULL);
    if (!sc) return 0;
    HDC dc = CreateCompatibleDC(sc);
    HBITMAP bmp = CreateCompatibleBitmap(sc, w, h);
    HGDIOBJ old = SelectObject(dc, bmp);
    BitBlt(dc, 0, 0, w, h, sc, 0, 0, SRCCOPY);
    BITMAPINFO bi;
    ZeroMemory(&bi, sizeof(bi));
    bi.bmiHeader.biSize = sizeof(BITMAPINFOHEADER);
    bi.bmiHeader.biWidth = w;
    bi.bmiHeader.biHeight = -h;
    bi.bmiHeader.biPlanes = 1;
    bi.bmiHeader.biBitCount = 32;
    bi.bmiHeader.biCompression = BI_RGB;
    unsigned char* buf = (unsigned char*)malloc((size_t)w * h * 4);
    unsigned int hash = 5381;
    if (buf) {
        GetDIBits(dc, bmp, 0, h, buf, &bi, DIB_RGB_COLORS);
        size_t total = (size_t)w * h * 4;
        for (size_t i = 0; i < total; i += 9973) hash = hash * 33 ^ buf[i];
        free(buf);
    }
    SelectObject(dc, old);
    DeleteObject(bmp);
    DeleteDC(dc);
    ReleaseDC(NULL, sc);
    return hash;
}

static LRESULT CALLBACK llk(int c, WPARAM w, LPARAM l) { return CallNextHookEx(NULL, c, w, l); }

int main(void) {
    WNDCLASSA wc;
    ZeroMemory(&wc, sizeof(wc));
    wc.lpfnWndProc = WndProc;
    wc.hInstance = GetModuleHandleA(NULL);
    wc.lpszClassName = "JyTestCapWnd";
    RegisterClassA(&wc);
    HWND hw = CreateWindowExA(WS_EX_TOPMOST, "JyTestCapWnd", "testcap", WS_POPUP | WS_VISIBLE,
                              40, 40, 320, 220, NULL, NULL, wc.hInstance, NULL);
    ShowWindow(hw, SW_SHOW);
    printf("testcap ready pid=%lu hwnd=%p\n", (unsigned long)GetCurrentProcessId(), (void*)hw);
    fflush(stdout);
    unsigned int tick = 0;
    for (;;) {
        tick++;
        g_color = (int)tick;
        InvalidateRect(hw, NULL, TRUE);
        UpdateWindow(hw);
        Sleep(350);
        unsigned int hsh = capture_hash();
        INPUT in;
        ZeroMemory(&in, sizeof(in));
        in.type = INPUT_MOUSE;
        in.mi.dwFlags = MOUSEEVENTF_MOVE;
        UINT si = SendInput(1, &in, sizeof(INPUT));
        HHOOK hk = SetWindowsHookExW(WH_KEYBOARD_LL, llk, GetModuleHandleA(NULL), 0);
        if (hk) UnhookWindowsHookEx(hk);
        printf("frame=%u hash=%08x sendinput=%u llhook=%d\n", tick, hsh, si, hk != NULL);
        fflush(stdout);
    }
    return 0;
}
