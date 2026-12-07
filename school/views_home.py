"""Public home - always show designed landing."""
from django.shortcuts import render, redirect
from django.http import HttpResponse


def home(request):
    try:
        if hasattr(request, 'user') and request.user.is_authenticated:
            return redirect('dashboard')
    except Exception:
        pass
    try:
        return render(request, 'school/home.html')
    except Exception as e:
        # Full design still, without template engine (last resort)
        return HttpResponse(FALLBACK_LANDING, content_type='text/html')


FALLBACK_LANDING = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Subject · APA</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#0b0618;--border:rgba(255,255,255,.08);--muted:#a5b0c4;--accent:#7c5cfc;--accent-2:#a78bfa;--pink:#e879f9}
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,sans-serif;color:#f8fafc;min-height:100vh;
background:radial-gradient(900px 500px at 15% -10%,#4c1d95 0%,transparent 55%),radial-gradient(800px 480px at 90% 10%,#1e3a8a 0%,transparent 50%),var(--bg)}
.nav{display:flex;justify-content:space-between;align-items:center;padding:1rem 1.5rem;max-width:1100px;margin:0 auto}
.logo{font-weight:800;font-size:1.25rem;color:#fff;text-decoration:none}.logo span{color:var(--accent-2)}
.btn{border-radius:999px;padding:.65rem 1.25rem;font-weight:600;text-decoration:none;display:inline-block}
.btn-p{background:var(--accent);color:#fff}.btn-s{border:1px solid var(--border);color:#fff;margin-right:.5rem}
.hero{max-width:1100px;margin:0 auto;padding:2rem 1.5rem 4rem;display:grid;grid-template-columns:1.1fr .9fr;gap:2.5rem;align-items:center}
@media(max-width:900px){.hero{grid-template-columns:1fr}}
h1{font-size:clamp(2.2rem,5vw,3.2rem);font-weight:800;letter-spacing:-.04em;line-height:1.1}
h1 span{background:linear-gradient(90deg,var(--accent-2),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}
p{color:var(--muted);line-height:1.55;max-width:32rem}
.panel{background:rgba(21,16,34,.85);border:1px solid var(--border);border-radius:20px;padding:1.5rem}
.row{display:flex;gap:.85rem;padding:.85rem 0;border-bottom:1px solid var(--border)}.row:last-child{border-bottom:0}
.row i{width:40px;height:40px;border-radius:12px;background:rgba(124,92,252,.15);color:var(--accent-2);display:flex;align-items:center;justify-content:center}
.pill{display:inline-block;background:rgba(124,92,252,.15);color:var(--accent-2);font-weight:600;font-size:.8rem;padding:.35rem .85rem;border-radius:999px;margin-bottom:1rem}
footer{text-align:center;color:var(--muted);font-size:.85rem;padding:2rem}
</style></head><body>
<nav class="nav"><a class="logo" href="/">Subject<span>.</span></a>
<div><a class="btn btn-s" href="/login/">Login</a><a class="btn btn-p" href="/login/">Sign in</a></div></nav>
<section class="hero">
<div><div class="pill">Virtual Anderson Prep Academy</div>
<h1>Your classes.<br><span>One place.</span></h1>
<p>Courses, assignments, live Meet sessions, and teacher support for APA students in grades 9-12.</p>
<p style="margin-top:1.5rem"><a class="btn btn-p" href="/login/">Sign in</a>
<a class="btn btn-s" href="/catalog/">Browse courses</a></p>
<p style="font-size:.85rem">Accounts are created by teachers. If you need a login, ask your teacher.</p></div>
<div class="panel">
<div class="row"><i class="bi bi-journal-bookmark"></i><div><strong>Classroom</strong><br><span style="color:var(--muted);font-size:.85rem">Announcements, work, and Meet links together</span></div></div>
<div class="row"><i class="bi bi-clipboard-check"></i><div><strong>Assignments</strong><br><span style="color:var(--muted);font-size:.85rem">Submit work and see feedback in one dashboard</span></div></div>
<div class="row"><i class="bi bi-camera-video"></i><div><strong>Live classes</strong><br><span style="color:var(--muted);font-size:.85rem">Google Meet built into each section</span></div></div>
<div class="row"><i class="bi bi-shield-check"></i><div><strong>Teacher oversight</strong><br><span style="color:var(--muted);font-size:.85rem">Staff-managed accounts and clear roles</span></div></div>
</div></section>
<footer>Subject · Anderson Preparatory Academy · Grades 9-12</footer>
</body></html>"""
