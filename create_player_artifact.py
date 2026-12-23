import os
import base64

art_dir = r"C:\Users\Amar Pratap Singh\.gemini\antigravity\brain\d1e26604-00f3-4bde-b93c-0dbeb134b3a9"
mp4_path = os.path.join(art_dir, "db_schema_documentation_suite_ad.mp4")
html_path = os.path.join(art_dir, "promo_video_ad.html")

with open(mp4_path, "rb") as f:
    b64_data = base64.b64encode(f.read()).decode("utf-8")

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Promo Ad Video: DB Schema Documentation Suite</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    .video-glow {{
      box-shadow: 0 0 25px rgba(52, 211, 153, 0.15), 0 20px 25px -5px rgba(0, 0, 0, 0.5);
    }}
    .scene-btn:hover {{
      transform: translateY(-2px);
    }}
  </style>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-4 sm:p-6 flex flex-col items-center justify-center min-h-screen">

  <div class="max-w-4xl w-full bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-2xl p-5 sm:p-6 shadow-xl backdrop-blur-md">
    
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[var(--border)] mb-5">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center font-bold text-xl border border-emerald-500/40">
          ▶
        </div>
        <div>
          <h1 class="text-[var(--foreground)] font-bold text-lg sm:text-xl tracking-tight">Database Schema Suite — Promotional Short Ad</h1>
          <p class="text-[var(--muted-foreground)] text-xs sm:text-sm">18s High-Definition Motion Graphic Teaser (H.264 / AAC Audio)</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <span class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
          ● Ready to Post / Share
        </span>
      </div>
    </div>

    <!-- Video Container -->
    <div class="relative w-full rounded-xl overflow-hidden bg-black aspect-video video-glow border border-[var(--border)]">
      <video id="adVideo" class="w-full h-full object-cover" controls preload="auto" playsinline>
        <source src="data:video/mp4;base64,{b64_data}" type="video/mp4">
        Your browser does not support the video tag.
      </video>
    </div>

    <!-- Scene Quick Jump Bar -->
    <div class="mt-4 pt-3">
      <div class="text-xs font-semibold text-[var(--muted-foreground)] uppercase tracking-wider mb-2">Jump to Storyboard Scene:</div>
      <div class="grid grid-cols-2 sm:grid-cols-5 gap-2">
        <button onclick="jumpTo(0)" class="scene-btn transition-all text-xs font-medium py-2 px-3 rounded-lg bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-emerald-600 hover:text-white border border-[var(--border)] text-center">
          0:00 • The Problem
        </button>
        <button onclick="jumpTo(3.5)" class="scene-btn transition-all text-xs font-medium py-2 px-3 rounded-lg bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-emerald-600 hover:text-white border border-[var(--border)] text-center">
          0:03 • 1-Click Setup
        </button>
        <button onclick="jumpTo(7.5)" class="scene-btn transition-all text-xs font-medium py-2 px-3 rounded-lg bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-emerald-600 hover:text-white border border-[var(--border)] text-center">
          0:07 • AI Semantic
        </button>
        <button onclick="jumpTo(11.5)" class="scene-btn transition-all text-xs font-medium py-2 px-3 rounded-lg bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-emerald-600 hover:text-white border border-[var(--border)] text-center">
          0:11 • 4 Deliverables
        </button>
        <button onclick="jumpTo(15.0)" class="scene-btn transition-all text-xs font-medium py-2 px-3 rounded-lg bg-[var(--secondary)] text-[var(--secondary-foreground)] hover:bg-emerald-600 hover:text-white border border-[var(--border)] text-center">
          0:15 • Call to Action
        </button>
      </div>
    </div>

    <!-- Features & Download Footer -->
    <div class="mt-6 pt-4 border-t border-[var(--border)] flex flex-col sm:flex-row items-center justify-between gap-4">
      <div class="text-xs text-[var(--muted-foreground)] leading-relaxed">
        <span class="font-semibold text-[var(--foreground)]">File Location:</span> <code class="bg-[var(--secondary)] px-1.5 py-0.5 rounded text-[11px]">db_schema_documentation_suite_ad.mp4</code> (1.22 MB)
      </div>
      <div class="flex items-center gap-3">
        <a id="downloadBtn" href="data:video/mp4;base64,{b64_data}" download="db_schema_documentation_suite_ad.mp4" 
           class="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-600 text-slate-950 font-bold text-xs shadow-md transition-all">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path></svg>
          Download Video (.mp4)
        </a>
      </div>
    </div>

  </div>

  <script>
    const video = document.getElementById('adVideo');
    function jumpTo(sec) {{
      video.currentTime = sec;
      video.play();
    }}
  </script>
</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Artifact created: {html_path} ({os.path.getsize(html_path) / (1024*1024):.2f} MB)")
