"""Install Gaffer into Blender's addons dir. Run inside Blender or with blender --python."""
import shutil, pathlib, bpy
src = pathlib.Path(__file__).parent / "gaffer"
dst = pathlib.Path(bpy.utils.user_resource('SCRIPTS', path='addons')) / "gaffer"
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
print('Installed to', dst)
