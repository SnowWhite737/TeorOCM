//---------------------------------------------------------------------------

#include <vcl.h>
#pragma hdrstop
#include <tchar.h>
//---------------------------------------------------------------------------
USEFORM("..\..\plugins\Astros\StarboxC\src\fcNetTable.cpp", FormNetTable);
USEFORM("..\..\plugins\Astros\StarboxC\src\fcNetScene.cpp", FormNetScene);
//---------------------------------------------------------------------------
int WINAPI _tWinMain(HINSTANCE, HINSTANCE, LPTSTR, int)
{
	try
	{
		Application->Initialize();
		Application->MainFormOnTaskBar = true;
	Application->CreateForm(__classid(TFormNetScene), &FormNetScene);
		Application->CreateForm(__classid(TFormNetTable), &FormNetTable);
		Application->Run();
	}
	catch (Exception &exception)
	{
		Application->ShowException(&exception);
	}
	catch (...)
	{
		try
		{
			throw Exception("");
		}
		catch (Exception &exception)
		{
			Application->ShowException(&exception);
		}
	}
	return 0;
}
//---------------------------------------------------------------------------
