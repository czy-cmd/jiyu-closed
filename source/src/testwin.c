// testwin.c - window hiding / minimizing test target (x86)
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
static LRESULT CALLBACK WP(HWND h, UINT m, WPARAM w, LPARAM l) { return DefWindowProcA(h, m, w, l); }
int main(void) {
    WNDCLASSA wc; ZeroMemory(&wc, sizeof(wc)); wc.lpfnWndProc = WP; wc.hInstance = GetModuleHandleA(NULL);
    wc.lpszClassName = "JySmall"; RegisterClassA(&wc);
    HWND small = CreateWindowExA(0, "JySmall", "small", WS_OVERLAPPEDWINDOW | WS_VISIBLE, 60, 60, 240, 160, NULL, NULL, wc.hInstance, NULL);
    printf("ready pid=%lu\n", (unsigned long)GetCurrentProcessId()); fflush(stdout);
    HWND big = NULL, small2 = NULL;
    for (int t = 0;; t++) {
        if (t == 4 && !big) {
            big = CreateWindowExA(WS_EX_TOPMOST, "JySmall", "big", WS_POPUP | WS_VISIBLE, 0, 0, GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN), NULL, NULL, wc.hInstance, NULL);
            printf("big created\n"); fflush(stdout);
        }
        if (t == 6 && !small2) {
            small2 = CreateWindowExA(0, "JySmall", "small2", WS_OVERLAPPEDWINDOW | WS_VISIBLE, 120, 120, 240, 160, NULL, NULL, wc.hInstance, NULL);
            printf("small2 created vis=%d iconic=%d\n", small2 ? IsWindowVisible(small2) : 0, small2 ? IsIconic(small2) : 0); fflush(stdout);
        }
        if (t == 8 && small2) {
            ShowWindow(small2, SW_SHOW);
            printf("small2 after SW_SHOW iconic=%d\n", IsIconic(small2)); fflush(stdout);
        }
        { MSG m; while (PeekMessageA(&m, NULL, 0, 0, PM_REMOVE)) { TranslateMessage(&m); DispatchMessageA(&m); } }
        Sleep(500);
        printf("t=%d big_vis=%d big_iconic=%d s2_vis=%d s2_iconic=%d\n", t,
               big ? IsWindowVisible(big) : 0, big ? IsIconic(big) : 0,
               small2 ? IsWindowVisible(small2) : 0, small2 ? IsIconic(small2) : 0);
        fflush(stdout);
    }
    return 0;
}
