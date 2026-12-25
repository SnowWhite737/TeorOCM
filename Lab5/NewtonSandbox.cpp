#include <vcl.h>
#pragma hdrstop
#include "build/SandboxObjects.h"
#pragma link "build\\ndNewton.lib"
#pragma link "opengl32.lib"
#pragma link "glu32.lib"
#pragma link "rtl.bpi"
#pragma link "vcl.bpi"

extern int main(int argc, char **argv);
int WINAPI wWinMain(HINSTANCE, HINSTANCE, LPWSTR, int)
{
    char name[] = "NewtonSandbox";
    char *args[] = {name, 0};
    return main(1, args);
}

