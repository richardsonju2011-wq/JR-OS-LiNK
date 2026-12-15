import gi, glob, subprocess, time
gi.require_version('Gtk','3.0')
gi.require_version('Gst','1.0')
from gi.repository import Gtk, Gst, GLib, Gdk
import os
Gst.init(None)
win=Gtk.Window()
win.set_decorated(False)
win.set_resizable(True)
screen=Gdk.Screen.get_default()
win.move(0,0)
win.set_default_size(screen.get_width(),screen.get_height())
win.resize(screen.get_width(),screen.get_height())
win.fullscreen()
win.connect('destroy',Gtk.main_quit)
stack=Gtk.Stack()
stack.set_hexpand(True)
stack.set_vexpand(True)
stack.set_homogeneous(False)
win.add(stack)
label=Gtk.Label()
label.set_markup('<span foreground="#60a5fa" size="32000" weight="bold">JR OS LiNK</span>\n\n<span foreground="white" size="18000">Connect your capture card</span>\n\n<span foreground="#94a3b8">Waiting for video input</span>')
css=Gtk.CssProvider()
css.load_from_data(b'window, stack { background-color: #080c14; }')
Gtk.StyleContext.add_provider_for_screen(win.get_screen(),css,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
stack.add_named(label,'waiting')
pipeline=None
device=None
widget=None
last_frame=0
started=0
prefer_gl=True
frames=0
last_report=time.monotonic()
def brightness():
    for d in glob.glob('/sys/class/backlight/*'):
        try:
            with open(d+'/max_brightness') as f: maximum=f.read().strip()
            with open(d+'/brightness','w') as f: f.write(maximum)
            with open(d+'/actual_brightness') as f: actual=f.read().strip()
            print('Backlight',d,actual,'/',maximum,flush=True)
        except OSError as e: print('Backlight:',e,flush=True)
    return False
def diagnostics():
    for cmd in (['xrandr','--current'],['glxinfo','-B']):
        try: print(subprocess.check_output(cmd,text=True,stderr=subprocess.STDOUT,timeout=5),flush=True)
        except Exception as e: print(e,flush=True)
    return False
def stop():
    global pipeline,device,widget
    stack.set_visible_child_name('waiting')
    if pipeline:
        pipeline.set_state(Gst.State.NULL)
    if widget:
        stack.remove(widget)
    pipeline=device=widget=None
def candidates():
    for d in sorted(glob.glob('/dev/v4l/by-id/*video-index0')+glob.glob('/dev/video*')):
        try:
            p=subprocess.check_output(['udevadm','info','-q','property','-n',d],text=True,timeout=2)
            f=subprocess.check_output(['v4l2-ctl','-d',d,'--list-formats-ext'],text=True,timeout=2)
            if 'ID_BUS=usb' in p and any(x in f for x in ('MJPG','YUYV','NV12')):
                yield d
        except (OSError,subprocess.SubprocessError): pass
def frame_probe(pad,info):
    global last_frame,frames
    frames+=1
    last_frame=time.monotonic()
    return Gst.PadProbeReturn.OK
def tick():
    global pipeline,device,widget,last_frame,started,prefer_gl,frames,last_report
    if pipeline:
        bus=pipeline.get_bus()
        msg=bus.pop_filtered(Gst.MessageType.ERROR|Gst.MessageType.EOS)
        if msg or time.monotonic()-max(last_frame,started)>8:
            if msg and msg.type==Gst.MessageType.ERROR: print(msg.parse_error(),flush=True)
            prefer_gl=not prefer_gl
            stop()
        elif last_frame>started:
            stack.set_visible_child_name('video')
            if time.monotonic()-last_report>=5:
                print('Video allocation:',widget.get_allocated_width(),widget.get_allocated_height(),'window:',win.get_size(),'FPS:',round(frames/(time.monotonic()-last_report),1),flush=True)
                frames=0
                last_report=time.monotonic()
        return True
    device=next(candidates(),None)
    if not device: return True
    backends=['glupload ! glcolorconvert ! gtkglsink name=screen sync=false','videoconvert ! gtksink name=screen sync=false']
    if not prefer_gl: backends.reverse()
    for desc in backends:
        try:
            pipeline=Gst.parse_launch('v4l2src name=source ! decodebin ! queue max-size-buffers=2 max-size-bytes=0 max-size-time=0 leaky=downstream ! '+desc)
            pipeline.get_by_name('source').set_property('device',device)
            sink=pipeline.get_by_name('screen')
            sink.set_property('force-aspect-ratio',False)
            print('Display mode: fill native widescreen panel (16:9 target)',flush=True)
            widget=sink.get_property('widget')
            widget.set_hexpand(True)
            widget.set_vexpand(True)
            widget.set_halign(Gtk.Align.FILL)
            widget.set_valign(Gtk.Align.FILL)
            stack.add_named(widget,'video')
            widget.show()
            sink.get_static_pad('sink').add_probe(Gst.PadProbeType.BUFFER,frame_probe)
            started=time.monotonic()
            last_frame=0
            frames=0
            last_report=started
            if pipeline.set_state(Gst.State.PLAYING)==Gst.StateChangeReturn.FAILURE: raise RuntimeError('pipeline startup failed')
            print('Capture backend:',desc,flush=True)
            return True
        except Exception as e:
            print(e,flush=True)
            stop()
            device=next(candidates(),None)
            if not device: break
    return True
win.show_all()
win.fullscreen()
GLib.timeout_add(500,brightness)
GLib.timeout_add(3000,brightness)
GLib.timeout_add(8000,brightness)
GLib.timeout_add(1000,diagnostics)
stack.set_visible_child_name('waiting')
GLib.timeout_add(1000,tick)
Gtk.main()
