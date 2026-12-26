// Minimal declarations (no system headers): lets the clang bundled with Lean build these programs on Windows.
#pragma once
typedef unsigned long long u64; typedef long long i64; typedef unsigned int u32; typedef unsigned char u8;
typedef void FILE; typedef void* HANDLE; typedef unsigned long DWORD;
FILE* __acrt_iob_func(unsigned); 
#define stdout (__acrt_iob_func(1))
#define stderr (__acrt_iob_func(2))
int printf(const char*,...); int fprintf(FILE*,const char*,...); int snprintf(char*,u64,const char*,...); int fflush(FILE*); FILE* fopen(const char*,const char*); int fclose(FILE*);
u64 fread(void*,u64,u64,FILE*); u64 fwrite(const void*,u64,u64,FILE*); i64 _ftelli64(FILE*); int _chsize_s(int,i64); int _fileno(FILE*);
void* malloc(u64); void* calloc(u64,u64); void* realloc(void*,u64); void free(void*); void* memset(void*,int,u64); void* memcpy(void*,const void*,u64);
void qsort(void*,u64,u64,int(*)(const void*,const void*)); void exit(int); u64 strtoull(const char*,char**,int); int atoi(const char*);
double log(double); double sqrt(double);
__declspec(dllimport) HANDLE CreateThread(void*,u64,DWORD(*)(void*),void*,DWORD,DWORD*);
__declspec(dllimport) DWORD WaitForSingleObject(HANDLE,DWORD); __declspec(dllimport) int CloseHandle(HANDLE);
__declspec(dllimport) void Sleep(DWORD); __declspec(dllimport) u64 GetTickCount64(void);
__declspec(dllimport) HANDLE GetCurrentProcess(void); __declspec(dllimport) int SetPriorityClass(HANDLE,DWORD);
typedef struct{void*p;} SRWLOCK; __declspec(dllimport) void AcquireSRWLockExclusive(SRWLOCK*); __declspec(dllimport) void ReleaseSRWLockExclusive(SRWLOCK*);
typedef struct{u8 ac,flag,pct,sys; DWORD life,full;} POWER; __declspec(dllimport) int GetSystemPowerStatus(POWER*);
static void* xm(void*p,const char*w){ if(!p){ fprintf(stderr,"out of memory: %s\n",w); exit(1);} return p; }
static double now(void){ return GetTickCount64()/1000.0; }
// run f(index, thread) for index in [a,b) on th threads, dynamic schedule, one index at a time
typedef void (*JOB)(i64,int); static JOB g_f; static volatile i64 g_i; static i64 g_b;
static DWORD g_w(void*a){ for(;;){ i64 i=__atomic_fetch_add(&g_i,1,__ATOMIC_SEQ_CST); if(i>=g_b) return 0; g_f(i,(int)(i64)a);} }
static void par(i64 a,i64 b,int th,JOB f){ HANDLE h[64]; g_f=f; g_i=a; g_b=b; if(b-a<th) th=(int)(b-a);
  for(int t=0;t<th;t++) h[t]=xm(CreateThread(0,1<<20,g_w,(void*)(i64)t,0,0),"thread");
  for(int t=0;t<th;t++){ WaitForSingleObject(h[t],0xFFFFFFFF); CloseHandle(h[t]); } }
