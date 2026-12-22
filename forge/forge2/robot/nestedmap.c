/* TEST RIG ONLY. The headless Linux build of QuestZDoom 17.3 maps its bone buffer while it is already mapped (HWDrawInfo::ProcessScene maps
   it, BoneBuffer::UploadBones maps it again). Buffers that stay mapped (desktop OpenGL 4.4) and the Quest build's shadow copy
   (MALI_BUFFER_WORKAROUND) do not mind; a plain GLES driver answers NULL, and every boned model stands in its rest pose. Here the second
   request gets the first one's pointer, which is what the other two do. It takes the place of the rig's libGLESv3.so and passes everything else on:
   gcc -shared -fPIC -o <rig>/libGLESv3.so nestedmap.c -Wl,--no-as-needed -l:libGLESv2.so.2 -ldl   (robot.py does it) */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stddef.h>
void *glMapBufferRange(unsigned t, ptrdiff_t o, ptrdiff_t n, unsigned a)
{
	static void *(*real)(unsigned, ptrdiff_t, ptrdiff_t, unsigned);
	static void (*ptr)(unsigned, unsigned, void **);
	static unsigned (*err)(void);
	if (!real)
	{
		void *h = dlopen("libGLESv2.so.2", RTLD_NOW);
		real = dlsym(h, "glMapBufferRange"); ptr = dlsym(h, "glGetBufferPointerv"); err = dlsym(h, "glGetError");
	}
	void *p = real(t, o, n, a);
	if (!p && ptr) { if (err) err(); ptr(t, 0x88BD /* GL_BUFFER_MAP_POINTER */, &p); }
	return p;
}
