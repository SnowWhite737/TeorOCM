from pathlib import Path
def adapt(base,src):
 def change(path,old,new):
  f=base/path
  data=(src/path).read_bytes()
  assert old in data
  data=b'// C++Builder lab: optional automated scene check\n'+data.replace(old,new)
  if f.read_bytes()!=data:f.write_bytes(data)
 change('applications/ndSandbox/ndDemoEntityManager.cpp',b'(DEFAULT_SCENE)',b'(getenv("LAB5_SCENE") ? ndClamp(atoi(getenv("LAB5_SCENE")),0,21) : DEFAULT_SCENE)')
 change('sdk/dRender/Backends/RenderOpenGl/ndRenderContext.cpp',b'glfwSwapBuffers(m_mainFrame);',br"""
    static int frame=0;
    if (getenv("LAB5_CAPTURE") && ++frame==45) {
        int w,h;
        glfwGetFramebufferSize(m_mainFrame,&w,&h);
        unsigned char* pixels=new unsigned char[w*h*4];
        glReadPixels(0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,pixels);
        FILE* file=fopen("frame.rgba","wb");
        if (file) {
            fwrite(&w,4,1,file);
            fwrite(&h,4,1,file);
            fwrite(pixels,4,w*h,file);
            fclose(file);
        }
        delete[] pixels;
        glfwSetWindowShouldClose(m_mainFrame,1);
    }
    glfwSwapBuffers(m_mainFrame);""")

