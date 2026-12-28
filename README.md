# Automatic-Cartoon-Engine

[කතාව ඇතුළත් කරන්න](https://github.com/indikaki/Automatic-Cartoon-Engine/actions/workflows/generate.yml) → **Run workflow** → **script** → **Run workflow**. හිස්ව යැව්වොත් [අපූරු කැලෑවේ හොඳම යාළුවෝ](lotus/stories/forest-friends.json) render වෙනවා. Run එක අවසන් වුණාම **Artifacts → Script-Video** විවෘත කරන්න. ZIP එකේ MP4 එකත් render සැලැස්මත් තියෙනවා.

## අලුත් කතාවක්

පේළි කිහිපයක් තියෙන පිටපතක් නම් [lotus/stories](lotus/stories) ඇතුළට UTF-8 .txt, .md හෝ .json ගොනුවක් දාලා main එකට commit කරන්න. එකවර වෙනස් කළ කතා සියල්ලටම වෙන වෙනම වීඩියෝ ලැබෙනවා. Public repository එකට දාන පිටපත් ප්‍රසිද්ධ වෙනවා.

```text
කතාවේ නම: අපූරු කැලෑවේ හොඳම යාළුවෝ
දර්ශනය 01: ලස්සන උදෑසනක්
දර්ශනය (Visual): කැලෑවක්. දිය ඇල්ලක් ගලා හැලෙනවා. ටිකිරි පැන එයි.
කිකී (ගිරවා): සුබ උදෑසනක් හැමෝටම! අද නම් හරිම ලස්සන දවසක්!
ටිකිරි (හාවා): ඔව් කිකී, අපි අද දිය ඇල්ල ළඟට ගිහින් සෙල්ලම් කරමුද?
```

Repeat the numbered heading, visual line and dialogue lines for each scene. English labels Scene 1, Visual and Narrator work too. The two speech models are Sinhala. Use a species in parentheses after an unfamiliar speaker name. The planner uses keywords. A new drawing or motion needs code. Unsupported combinations can fail and unrecognized visual details can be omitted.

## Scene controls

* [Original Lotus Lake](lotus/lake.cpp) uses lotus_lake, bird/fly and fish/jump. Explicit actors replace the default birds and fish.
* [Story artwork](lotus/forest.hpp) supports forest_waterfall, waterfall_rocks, forest_mud_pit, forest_sunset, village, city and park. Actors include bear, rabbit, lion, deer, parrot, human and car. Actions include idle, hop, pull, clap, walk and drive. Parrots fly automatically.
* For precise blocking use JSON like [Forest Friends](lotus/stories/forest-friends.json). Positions use a 1280 × 720 design grid rendered at 1920 × 1080 and 30 fps. Actor start delays an entrance, dx and dy set displacement, face is 1 or -1, scale adjusts size. The rescue flag uses the coordinated blocking in scene 3. Copy those positions together.
* Scene duration is a minimum, extended to accommodate speech up to 120 seconds per scene. Lead sets the delay before speech. Each dialogue speaker matches an actor. The voice field selects ashoka or dilu. හැමෝම animates all mouths with one voice. Mouth opening follows audio energy.
* For local artwork checks on Linux install Python 3.11, g++, libcairo2 and FFmpeg. From the repository root run `mkdir -p frames && python3 lotus/generate.py lotus/stories/forest-friends.json frames --frames`. This skips speech. For a full render follow the [workflow](.github/workflows/generate.yml) model setup and run `python3 lotus/generate.py lotus/stories/forest-friends.json output.mp4`.
