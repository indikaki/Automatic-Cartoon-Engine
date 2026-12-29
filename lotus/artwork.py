"""Optional reusable painted background plates for the original Cairo renderer."""
from pathlib import Path
import struct
import re
ROOT = Path(__file__).resolve().parent / "artwork"

def plate(scene):
    name = scene.get("artwork")
    if name is None:
        return None
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+\.png", name):
        raise ValueError("Artwork must be a PNG filename")
    path = ROOT / name
    if ROOT.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError("Missing artwork: " + name)
    with path.open("rb") as f:
        header = f.read(24)
    if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError("Invalid PNG artwork")
    w,h = struct.unpack(">II",header[16:24])
    if not (1280 <= w <= 4096 and 720 <= h <= 4096 and abs(w/h-16/9)<.015):
        raise ValueError("Use a 16:9 artwork plate, at least 1280x720")
    if scene["background"] == "lotus_lake":
        raise ValueError("Keep original animated lake artwork")
    return path

CPP = r'''
extern "C" {
P cairo_image_surface_create_from_png(const char*);
int cairo_surface_status(P), cairo_image_surface_get_width(P), cairo_image_surface_get_height(P);
void cairo_set_source_surface(P,P,D,D);
}
void painted_world(const char* path){
 static P plate=cairo_image_surface_create_from_png(path);
 if(cairo_surface_status(plate)) {fprintf(stderr,"Invalid artwork PNG\n");exit(2);}
 cairo_save(c);
 cairo_scale(c,1280./cairo_image_surface_get_width(plate),720./cairo_image_surface_get_height(plate));
 cairo_set_source_surface(c,plate,0,0);cairo_paint(c);cairo_restore(c);
}
'''
