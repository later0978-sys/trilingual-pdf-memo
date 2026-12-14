typedef struct { long x, y; } Point;
__declspec(dllimport) int GetCursorPos(Point*);
__declspec(dllimport) short GetAsyncKeyState(int);
int _fltused = 0;
__declspec(dllexport) double Update(void* data) {
    Point pt;
    if (!(GetAsyncKeyState(1) & 0x8000) || !GetCursorPos(&pt)) return 0;
    return 1000000.0 + pt.y;
}
__declspec(dllexport) void Reload(void* data, void* rm, double* maximum) { *maximum=2000000.0; }
__declspec(dllexport) void Initialize(void** data, void* rm) { *data=rm; }
__declspec(dllexport) double Update2(int id) { return Update(0); }
