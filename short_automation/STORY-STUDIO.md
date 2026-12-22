# AutoTube Story Studio

Create 1080 × 1920 educational Shorts with an original animated guide, full-screen illustrated settings, foreground objects, narration and word captions. The style draws on the supplied reference's cartoon storytelling approach. The artwork is procedural 2D SVG. It does not reproduce the reference's detailed rendered scenes.

## Start

In PowerShell:

    Set-Location D:\AutoTube\short_automation
    & "D:\DockerDesktop\resources\bin\docker.exe" compose up -d --build remotion python

Open http://localhost:5678 and import workflows\autotube-story-studio.json as a new workflow. Edit Set Topic and execute the manual trigger. The MP4 and its storyboard JSON appear in videos.

The first Remotion build may take several minutes. Python scripts are bind-mounted. Restart python after subsequent Python API edits. Rebuild remotion after editing its source.

## Set Topic

- topic: Ask one specific question, such as "Why does the deep-sea anglerfish glow?"
- category: A short label, such as History, Psychology, Deep Sea or Health.
- researchNotes: Paste checked facts and source URLs. The local model cannot open these links.
- imageFiles: Optional comma-separated names of up to three JPG, PNG or WebP files in assets\story. Use material you own or have permission to use. Images appear as full-screen backgrounds in alternating scenes.
- visualStyle: cinematic uses the cartoon guide and illustrated settings. diagram uses timelines, comparisons and other schematic layouts.
- music: Enables the existing videos\background.mp3 at low volume when available.

## Topic ideas

- History: Why can surviving records give a misleading picture of the past?
- Psychology: Why do we notice a coincidence more after thinking about it?
- Deep sea: Why does the deep-sea anglerfish glow?
- Health: Why does sleep affect how alert we feel?

## Editorial review

The adjacent JSON contains narration, scene directions, supplied notes and timing warnings. Review facts, pronunciation, image rights and visual accuracy before uploading. Health information should be checked against reliable medical sources and reviewed by a qualified professional when appropriate. The workflow does not independently verify claims or publish to YouTube.

The original Pro Studio workflow remains supported. Without supplied images the visuals use built-in schematic cartoon objects. Specific historical settings, species and anatomy may need accurate licensed artwork.

## Troubleshooting

If Parse Script reports an invalid storyboard, run again or edit the AI Script Writer prompt. If rendering fails, inspect the service logs:

    & "D:\DockerDesktop\resources\bin\docker.exe" compose logs --tail 100 python remotion
