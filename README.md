# Automatic-Cartoon-Engine

[කතාව ඇතුළත් කරන්න](https://github.com/indikaki/Automatic-Cartoon-Engine/actions/workflows/generate.yml) → **Run workflow** → **script** → **Run workflow**. පිටපත පමණක් පරීක්ෂා කරන්න **check_only** තෝරන්න. එවිට හඬ හෝ වීඩියෝ සාදන්නේ නැහැ. හිස් පිටපතක් යැවිය නොහැකියි.

**Artifacts → Script-Video** තුළ `plans/manifest.json` ගොනුවෙන් දර්ශන ගණන සහ දෝෂ බලන්න. සාර්ථක render එකකදී `videos/` තුළ MP4 ගොනුත් `results.json` තුළ අදාළ පිටපත්වල නම් සහ ප්‍රතිඵලත් තියෙනවා. එක් පිටපතක් අසාර්ථක වුණත් සාර්ථක වූ අනෙක් පිටපත් ලබාගන්න පුළුවන්. එවිට run එක failed ලෙස පෙන්වනවා.

Code එක විතරක් වෙනස් කළාම වීඩියෝ හදන්නේ නැහැ. [Code tests](https://github.com/indikaki/Automatic-Cartoon-Engine/actions/workflows/check-code.yml) වෙනම ධාවනය වෙනවා.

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


## Check without rendering

Run `python lotus/batch.py check lotus/stories/forest-friends.json` to inspect the plan. Run `python -m unittest discover -s tests -v` for the automation tests. Neither command needs media tools or models. Validation checks the script structure and supported parameters. Speech duration and actual rendering are checked only during generation.

## Movement in forest scenes

* The story renderer uses the original Lotus bird paths. A parrot flies to a branch and folds its wings. Its target is computed from x + dx and y + dy, adjusted for headroom. The mud rescue includes a timed dive and return. Passing birds are scenery, independent of speaking roles.
* Use walk, dx and dy for a ground path. Negative dx moves left. The walking cycle places alternating feet using distance and character scale. Hop uses push-off, airtime and landing. The actor faces the travel direction while moving. Turn and ear movement are procedural.
* The waterfall bear approaches the hive and the rescue team walks into place when their script has no displacement. The supplied x and y in these cases are their destinations.
* For text scripts the planner recognizes walk and ඇවිද, with directions left and වමට. Separate individual directions with full stops or commas. For example, **කැලෑවේ වලසා දකුණට ඇවිදිනවා. හාවා වමට පනිනවා.** Use ඈතට or away for a rear view and toward for an approach. Use JSON for precise diagonal paths. This is a 2D rig with limited viewing angles.
* Tests compile story poses and check foot contacts, finished hops and branch touchdown with C++17. They do not produce a movie.

## Acting and framing

The forest animals react to dialogue timing. Listeners turn their eyes and heads toward the speaking role's planned position. Speaking animals use a small paw gesture when their paws are free. Expression changes use story context and a small set of Sinhala and English keywords. The fawn relaxes as the rescue finishes. The bear wears a red scarf and the rabbit wears a teal vest.

Forest scenes gently zoom toward the group after entrances. Set `"camera": false` in an individual scene to lock the wide shot. The camera uses estimated actor bounds, so review custom character layouts. The still-frame option uses approximate word timing and a fixed speaking mouth pose. Full renders use the recorded speech envelope and measured cue times.


## Ground movement

Forest animals turn for 0.24 s before moving and settle for 0.32 s after the path. The bear walks upright. The rabbit can walk or hop. The lion travels on four paws, then stands for gestures. The deer walks on four hooves. Each paw has its own lift and contact timing. The rescue entrance staggers the bear behind the lion unless start is explicit. These are procedural 2D views. Allow clearance between paths and enough scene time for arrival. Custom paths do not have automatic collision avoidance.
