// jyctl.c - simple CLI controller (x86), feasibility prototype
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>

#define SHM_NAME "Local\\JY_TK_SHM_V1"
#define SHM_MAGIC 0x4B544A59

typedef struct {
    DWORD magic;
    volatile LONG armed;
    volatile LONG flag_bcast;
    volatile LONG flag_aux;
    volatile LONG dll_status;
} Shm;

static int streqi(const char* a, const char* b) { return _stricmp(a, b) == 0; }

static DWORD find_pid(const char* exe) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snap == INVALID_HANDLE_VALUE) return 0;
    PROCESSENTRY32 pe; pe.dwSize = sizeof(pe);
    DWORD pid = 0;
    if (Process32First(snap, &pe)) {
        do { if (streqi(pe.szExeFile, exe)) { pid = pe.th32ProcessID; break; } } while (Process32Next(snap, &pe));
    }
    CloseHandle(snap);
    return pid;
}

static int kill_by_name(const char* exe) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snap == INVALID_HANDLE_VALUE) return 0;
    PROCESSENTRY32 pe; pe.dwSize = sizeof(pe);
    int n = 0;
    if (Process32First(snap, &pe)) {
        do {
            if (streqi(pe.szExeFile, exe)) {
                HANDLE h = OpenProcess(PROCESS_TERMINATE, FALSE, pe.th32ProcessID);
                if (h) { if (TerminateProcess(h, 0)) n++; CloseHandle(h); }
            }
        } while (Process32Next(snap, &pe));
    }
    CloseHandle(snap);
    return n;
}

static int enable_priv(void) {
    HANDLE tok = NULL;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, &tok)) return 0;
    TOKEN_PRIVILEGES tp;
    LUID luid;
    int ok = 0;
    if (LookupPrivilegeValueA(NULL, "SeDebugPrivilege", &luid)) {
        tp.PrivilegeCount = 1;
        tp.Privileges[0].Luid = luid;
        tp.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED;
        if (AdjustTokenPrivileges(tok, FALSE, &tp, sizeof(tp), NULL, NULL)) ok = 1;
    }
    CloseHandle(tok);
    return ok;
}

static void get_dll_path(char* out, DWORD n);

static int is_64bit_os(void) {
#ifdef _WIN64
    return 1;
#else
    BOOL wow = FALSE;
    IsWow64Process(GetCurrentProcess(), &wow);
    return wow ? 1 : 0;
#endif
}

static DWORD module_base(DWORD pid, const char* dll) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return 0;
    MODULEENTRY32 me; me.dwSize = sizeof(me);
    DWORD base = 0;
    if (Module32First(snap, &me)) {
        do { if (streqi(me.szModule, dll)) { base = (DWORD)(ULONG_PTR)me.modBaseAddr; break; } } while (Module32Next(snap, &me));
    }
    CloseHandle(snap);
    return base;
}

static DWORD inject_dll(DWORD pid, const char* dllpath) {
    if (module_base(pid, "jyhook.dll")) return 1;
    HANDLE hp = OpenProcess(PROCESS_CREATE_THREAD | PROCESS_VM_OPERATION | PROCESS_VM_WRITE | PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, FALSE, pid);
    if (!hp) { printf("OpenProcess failed: %lu\n", GetLastError()); return 0; }
    size_t len = strlen(dllpath) + 1;
    LPVOID mem = VirtualAllocEx(hp, NULL, len, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!mem) { printf("VirtualAllocEx failed: %lu\n", GetLastError()); CloseHandle(hp); return 0; }
    if (!WriteProcessMemory(hp, mem, dllpath, len, NULL)) { printf("WriteProcessMemory failed: %lu\n", GetLastError()); CloseHandle(hp); return 0; }
    HMODULE k32 = GetModuleHandleA("kernel32.dll");
    FARPROC loadlib = GetProcAddress(k32, "LoadLibraryA");
    HANDLE th = CreateRemoteThread(hp, NULL, 0, (LPTHREAD_START_ROUTINE)loadlib, mem, 0, NULL);
    if (!th) { printf("CreateRemoteThread failed: %lu\n", GetLastError()); VirtualFreeEx(hp, mem, 0, MEM_RELEASE); CloseHandle(hp); return 0; }
    WaitForSingleObject(th, 5000);
    DWORD code = 0;
    GetExitCodeThread(th, &code);
    CloseHandle(th);
    VirtualFreeEx(hp, mem, 0, MEM_RELEASE);
    CloseHandle(hp);
    if (code == 0) { printf("remote LoadLibrary returned 0\n"); return 0; }
    Sleep(300);
    return module_base(pid, "jyhook.dll") != 0;
}

static DWORD get_export_rva(const char* path, const char* name) {
    HANDLE f = CreateFileA(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, 0, NULL);
    if (f == INVALID_HANDLE_VALUE) return 0;
    DWORD sz = GetFileSize(f, NULL);
    unsigned char* d = (unsigned char*)malloc(sz);
    DWORD rd = 0;
    DWORD out = 0;
    if (d && ReadFile(f, d, sz, &rd, NULL) && rd > 0x200) {
        IMAGE_DOS_HEADER* dos = (IMAGE_DOS_HEADER*)d;
        if (dos->e_magic == IMAGE_DOS_SIGNATURE) {
            IMAGE_NT_HEADERS* nt = (IMAGE_NT_HEADERS*)(d + dos->e_lfanew);
            if (nt->Signature == IMAGE_NT_SIGNATURE) {
                DWORD erva = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_EXPORT].VirtualAddress;
                DWORD esz = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_EXPORT].Size;
                if (erva && erva + esz <= sz) {
                    IMAGE_EXPORT_DIRECTORY* ed = (IMAGE_EXPORT_DIRECTORY*)(d + erva);
                    DWORD* names = (DWORD*)(d + ed->AddressOfNames);
                    WORD* ords = (WORD*)(d + ed->AddressOfNameOrdinals);
                    DWORD* fns = (DWORD*)(d + ed->AddressOfFunctions);
                    for (DWORD i = 0; i < ed->NumberOfNames; i++) {
                        const char* nm = (const char*)(d + names[i]);
                        if (names[i] < sz && strcmp(nm, name) == 0) { out = fns[ords[i]]; break; }
                    }
                }
            }
        }
    }
    if (d) free(d);
    CloseHandle(f);
    return out;
}

static int eject_dll(DWORD pid) {
    DWORD base = module_base(pid, "jyhook.dll");
    if (!base) return 1;
    char dll[MAX_PATH];
    get_dll_path(dll, sizeof(dll));
    HMODULE k32 = GetModuleHandleA("kernel32.dll");
    FARPROC freelib = GetProcAddress(k32, "FreeLibrary");
    HMODULE local = LoadLibraryA(dll);
    DWORD remoteShut = 0;
    if (local) {
        FARPROC fp = GetProcAddress(local, "jyhook_shutdown");
        if (fp) remoteShut = base + ((DWORD)(ULONG_PTR)fp - (DWORD)(ULONG_PTR)local);
    }
    HANDLE hp = OpenProcess(PROCESS_CREATE_THREAD | PROCESS_VM_OPERATION | PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, FALSE, pid);
    if (!hp) { printf("OpenProcess failed: %lu\n", GetLastError()); return 0; }
    if (remoteShut) {
        HANDLE th = CreateRemoteThread(hp, NULL, 0, (LPTHREAD_START_ROUTINE)(ULONG_PTR)remoteShut, NULL, 0, NULL);
        if (th) { WaitForSingleObject(th, 5000); CloseHandle(th); }
    }
    Sleep(200);
    HANDLE th = CreateRemoteThread(hp, NULL, 0, (LPTHREAD_START_ROUTINE)freelib, (LPVOID)(ULONG_PTR)base, 0, NULL);
    if (th) { WaitForSingleObject(th, 3000); CloseHandle(th); }
    CloseHandle(hp);
    Sleep(300);
    return module_base(pid, "jyhook.dll") == 0;
}

static void get_dll_path(char* out, DWORD n) {
    char self[MAX_PATH];
    GetModuleFileNameA(NULL, self, MAX_PATH);
    char* p = strrchr(self, '\\');
    if (p) *(p + 1) = 0;
    snprintf(out, n, "%sjyhook.dll", self);
}

int main(int argc, char** argv) {
    const char* exe = "StudentMain.exe";
    const char* cmd = NULL;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--exe") == 0 && i + 1 < argc) exe = argv[++i];
        else if (!cmd) cmd = argv[i];
    }
    if (!cmd) {
        printf("usage: jyctl [--exe NAME] arm|disarm|status|inject|uninstall\n");
        return 1;
    }
    enable_priv();
    DWORD pid = find_pid(exe);
    if (!pid) { printf("[!] process not found: %s\n", exe); return 2; }

    if (strcmp(cmd, "status") == 0) {
        int inj = module_base(pid, "jyhook.dll") != 0;
        HANDLE hMap = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, SHM_NAME);
        printf("pid=%lu injected=%d", (unsigned long)pid, inj);
        if (hMap) {
            Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
            if (s) { printf(" armed=%ld dll_status=%ld", s->armed, s->dll_status); UnmapViewOfFile(s); }
            CloseHandle(hMap);
        }
        printf("\n");
        return 0;
    }

    if (strcmp(cmd, "inject") == 0) {
        char dll[MAX_PATH];
        get_dll_path(dll, sizeof(dll));
        if (!inject_dll(pid, dll)) { printf("[!] inject failed\n"); return 3; }
        HANDLE hMap = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0, sizeof(Shm), SHM_NAME);
        if (hMap) {
            Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
            if (s && s->magic != SHM_MAGIC) { memset(s, 0, sizeof(Shm)); s->magic = SHM_MAGIC; }
            if (s) UnmapViewOfFile(s);
            CloseHandle(hMap);
        }
        printf("[+] injected into pid=%lu\n", (unsigned long)pid);
        return 0;
    }

    if (strcmp(cmd, "arm") == 0) {
        char dll[MAX_PATH];
        get_dll_path(dll, sizeof(dll));
        if (!module_base(pid, "jyhook.dll")) {
            if (!inject_dll(pid, dll)) { printf("[!] inject failed\n"); return 3; }
        }
        HANDLE hMap = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0, sizeof(Shm), SHM_NAME);
        if (!hMap) { printf("[!] shm failed: %lu\n", GetLastError()); return 4; }
        Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
        if (!s) { printf("[!] map failed: %lu\n", GetLastError()); return 4; }
        if (s->magic != SHM_MAGIC) { memset(s, 0, sizeof(Shm)); s->magic = SHM_MAGIC; }
        int kid = kill_by_name("DispcapHelper.exe");
        s->armed = 1;
        for (int i = 0; i < 50 && s->dll_status == 0; i++) Sleep(50);
        printf("[+] armed (pid=%lu, killed dispcap=%d, dll_status=%ld)\n", (unsigned long)pid, kid, s->dll_status);
        UnmapViewOfFile(s);
        CloseHandle(hMap);
        return 0;
    }

    if (strcmp(cmd, "disarm") == 0) {
        HANDLE hMap = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, SHM_NAME);
        if (!hMap) { printf("[i] not armed\n"); return 0; }
        Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
        if (s) { s->armed = 0; UnmapViewOfFile(s); }
        CloseHandle(hMap);
        printf("[+] disarmed\n");
        return 0;
    }

    if (strcmp(cmd, "uninstall") == 0 || strcmp(cmd, "cleanup") == 0) {
        HANDLE hMap = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, SHM_NAME);
        if (hMap) {
            Shm* s = (Shm*)MapViewOfFile(hMap, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shm));
            if (s) { s->armed = 0; UnmapViewOfFile(s); }
            CloseHandle(hMap);
        }
        Sleep(150);
        int ok = eject_dll(pid);
        printf(ok ? "[+] dll ejected, hooks removed\n" : "[!] eject failed\n");
        return ok ? 0 : 5;
    }

    printf("unknown command\n");
    return 1;
}
