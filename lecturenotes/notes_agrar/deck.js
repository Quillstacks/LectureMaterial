/* Agro Artificial Intelligence, the slides.

   This file is the deck: one call per slide, in the order they are shown.
   index.html is the engine and draws them; you should not need to open it to
   change a slide. Save, reload the page, and the deck shows what is written
   here.

   rung({ ... })      a ladder slide, the 0.6 picture strip on the left
     scale    "1.5 cm"               dim line above the title, the ladder height
     title    "Bee"
     sub      "Quality check"        red line, the kind of AI
     eq       m`\hat y = \theta_0 + \theta_1 x`   equation below the cap, or a  
                                     list, one line each, aligned on their
                                     first = like align*. LaTeX maths between
                                     m` and `, set in Palatino like the beamer
                                     decks: Greek by name, _ and ^ with braces
                                     for more than one character, \sum_i,
                                     \argmin_\theta, \frac{a}{b}, \text{words},
                                     \red{term} for the DHBWred term. An unknown
                                     command prints its name on the slide.
     cap      the margin note, dim grey like the LaTeX tdmargin:
              a block of text between two backticks, ` ... `, over
              as many lines as you like. No quotes, no commas inside.
              A blank line starts a new paragraph, two blank lines (or
              one right after the opening backtick) make a wider gap.
              *word*           the one red word; pick one seen in the picture
              **lead**         a white lead-in word
              $p_{99}$         inline maths, same rules as eq; put an m in
                               front of the block, m` ... `, when it has
                               backslashes
     clip     "beeseg.mp4"           a file in media/; the still for print is
                                     the .jpg of the same name
     plot     {x:"Input", y:"Output"} the regression sketch instead of a clip:
                                     points, fitted quadratic with residuals,
                                     points leave, red new x is predicted;
                                     still:true shows it finished, points kept
     credit   "Clip: ..."            source line above the footer
     qr, url  "label", "https://..." a QR code, only when url is set

   questions({ ... }) three columns of questions, full width
     title    "Ihr und KI"
     cols     [{label: "Privat", q: "Eine Frage"}, ...]
              q can also be a list, ["Frage eins", "Frage zwei"], stacked

   cover({ ... }) and closing({ ... }) are the first and last slide; they
   carry no ladder and no footer.

   Park a slide by putting // in front of each of its lines. Every field ends
   with a comma. A typo shows an error page instead of the deck; the console
   (Alt+Cmd+J in Chrome) names the line.


   Mark's notes, from the first round:

   1. Gene (we need something else for this or you need to help me find an angle that works and I understand and can work on with undergraduades.)
   2. Root -
   3. Bee - Beeseg
    4. Leaf -
    5. Fruit -
    6. Plant -
    7. Animal - show pose estimation on cows?
    8. Herd - show the robo duck?
    9. Machine - our melking hand gif amazing hand in simulation or in real.
    10. Row -
    11. Greenhouse
    12. Field - Data analytics from historical data and own actions, then train and forcast - a shared model.
    13. Region - Temperature historical data.
    14. Planet - Show sentinel satelite imagery also with temp stress
    15. Orbit - Experiments in regolith in the rpm?

    I like the scale idea a lot... but maybe we need less scales, and then rather more different use-cases per scale?
    Also brain storm what other things we would have? Maybe more basic interests? Logistics? Predictive maintenance for famrers? Etc.
*/

cover({
  kicker: "Integrationsseminar",
  title:  "Agro Artificial Intelligence",
  author: "Prof. Dr.-Ing. Mark Schutera",
  place:  "DHBW Ravensburg",
});

questions({
  title: "About you and AI",
  cols: [
    {label: "", q: ["Who uses an AI tool regularly?",
                            "What is AI in one sentence?"]},
    {label: "",   q: ["What are you using AI for?",
                            "What keeps you from using AI?"]},
    {label: "",  q: ["Where does your farm or business use AI?",
                            "Where could AI help your farm? "]},
  ],
});

rung({
  title:  "It's all about prediction from data.",
  plot:   {x: "Input", y: "Output"},
  eq:     [m`\hat y = \theta_0 + \theta_1 x + \theta_2 x^2`,
           m`\theta = \argmin_\theta \sum_i (y_i - \hat y_i)^2`],
  cap: m`
    **Fit.** $\theta$ is the curve with the smallest squared gaps to
    the known points.

    **Learn.** The points can go; the pattern stays in $\theta$.

    **Predict.** A *new* $x$ comes in and the curve answers with $\hat
    y$.
  `,
  credit: "Data is just made up. Drawn by me.",
});

rung({
  scale:  "0.3 nm",
  title:  "Nitrogen",
  sub:    "A Regression that helps you feed the world.",
  plot:   {x: "Nitrogen", y: "Yield", still: true},
  cap: `
    Same picture with units: kg nitrogen per hectare in, tonnes of
    wheat out.

    These kinds of pattern can be found anywhere really.

    It usually starts with your own data, your own trial strips,
    logged over a few seasons, fit the curve for your soil, variety
    and weather.
  `,
  credit: "Illustrative data, winter wheat. Drawn by me (who is not an Expert in Agriculture nor Chemistry, but you get the idea).",
});

// rung({
//   scale:  "1 nm",
//   title:  "Gene",
//   sub:    "Protein structure prediction",
//   cap:    ["From gene sequence to 3D shape", "A starting point for breeding"],
//   clip:   "alphafold.mp4",
//   credit: "Clip: Google DeepMind, AlphaFold, Apache-2.0. Recoloured, cropped.",
// });

// rung({ scale: "1 mm", title: "Root", cap: "Minirhizotron image and its mask", qr: "root segmentation" });

rung({
  scale:  "1.5 cm",
  title:  "Bee",
  sub:    "Segmentation and re-identification",
  cap: `

    AI can help us to access complex data in a more semantic meaning.


    Then we can use the information to model, monitor, and learn about
    things we care.

    Number of *bees*, their behaviour, pollen intake, illnesses, and
    so on.
  `,
  clip:   "beeseg.mp4",
  credit: "Clip: Two Bee or Not Two Bee, own project. Cropped.",
});

rung({
  scale:  "6 cm",
  title:  "Egg",
  sub:    "Quality check",
  cap: `
    Input: An image. Output: *Cracked* or intact.

    Quality control is also the beginning of large scale data
    collection.

    Each egg is one record: Where do cracks arise?
  `,
  clip:   "egg_quality.mp4",
  credit: "Footage: ZC-DINO-ER, github.com/tomorn112. Masks added with SAM 2.1.",
});

// rung({ scale: "10 cm", title: "Leaf", cap: "A phone diagnosing a leaf", qr: "disease on a phone" });

rung({
  scale:  "20 cm",
  title:  "Machine",
  sub:    "Embodied AI",
  cap: `
    Embodied AI: Sensor signals in, motor commands out.

    An erroneous motion can injure the animal.

    Milking with a *hand*: Thumb first, fingers in sequence.
  `,
  clip:   "milk_hand.mp4",
  credit: "Render of Amazing Hand, Pollen Robotics, CC BY 4.0, with own palm.",
});

rung({
  scale:  "25 cm",
  title:  "Rooster",
  sub:    "Imitation learning",
  cap: `
    A *walk* is hard to specify, easy to demonstrate.

    **Watch.** Track a rooster's joints on video.

    **Imitate.** The simulated robot reproduces the poses.

    **Walk.** Deployment on a MicroDuck.
  `,
  clip:   "microduck.mp4",
  credit: "Clip: Pollen Robotics, microduck_rl, Apache-2.0. Cut, cropped.",
});

// rung({ scale: "50 cm", title: "Plant", cap: "Laser weeding, plant by plant", qr: "laser weeding" });

rung({
  scale:  "1 m",
  title:  "Engine",
  sub:    "Predictive maintenance",
  cap: `
    Failures of an *engine* are rare; normal operation yields data
    daily.

    **Anomaly detection.** A model of normal behaviour flags
    deviations before the harvest stops.
  `,
  clip:   "engine_tractor.mp4",
  credit: "Clip: Johannes Maximilian, Wikimedia Commons, CC BY-SA 4.0. Cropped.",
});

rung({
  scale:  "2 m",
  title:  "Animal",
  sub:    "Pose estimation",
  cap: `
    Input: Video. Output: *Keypoints* on hoof, knee, hip, poll.

    Their trajectories yield stride length and stance duration;
    asymmetry can indicate lameness.
  `,
  clip:   "horse_pose.mp4",
  credit: "Clip: Niknejad et al. 2023, DLC_Horse dataset.",
});


rung({
  scale:  "20 m",
  title:  "Herd",
  sub:    "Behavior detection, modeling and analysis",
  cap: `
    One mask per *cow*, once per minute.

    Derived: Feeding, lying, standing, sun or shade.

    Do the cows use the panels as shade?
  `,
  clip:   "herd_behaviour.mp4",
  credit: "Clip: Cownting, own project.",
});

rung({
  scale:  "30 m",
  title:  "Stall",
  sub:    "Audio analysis",
  cap: `
    A microphone works in darkness and dust.

    Early detection of disease: Coughing, stress.

    The *bars* show a real poultry enclosure; a model reports
    deviations from normal.
  `,
  clip:   "poultry_wave.mp4",
  credit: "Sound: Work With Sounds / Museum of Municipal Engineering, CC BY 4.0. Waveform drawn by us.",
});

// rung({ scale: "36 m", title: "Row", cap: "A boom with only some nozzles firing", qr: "see and spray" });

rung({
  scale:  "200 m",
  title:  "Greenhouse",
  sub:    "Reinforcement learning",
  cap: `
    **Act.** Light, heating, irrigation, CO2.

    **Reward.** Crop revenue minus energy cost.

    **Learn.** In simulation first: A real *tomato* crop takes months.
  `,
  clip:   "tomato_growth.mp4",
  credit: "Clip: WoodworkCity, Wikimedia Commons, CC BY 3.0. Cut, cropped.",
});

rung({
  scale:  "500 m",
  title:  "Field",
  sub:    "Optimization",
  cap: `
    Input: Field geometry and working width. Output: A route.

    Objective: Minimal distance and diesel.

    No learning: Candidate routes are compared.

    Each of the *tracks* costs time and compacts soil.
  `,
  clip:   "field_harvest.mp4",
  credit: "Clip: MrAyrit, Wikimedia Commons, CC BY 3.0. Cut, cropped.",
});

rung({
  scale:  "1 km",
  title:  "Farm",
  sub:    "LLMs on farm data",
  cap: `
    Precondition: Digitalized, farm-owned databases.

    An LLM translates a question into a query, in *the user's own
    language*.

    The figures originate from the tables, not from the LLM.
  `,
  clip:   "farm_llm.mp4",
  credit: "Illustrative mockup with example numbers.",
});

// rung({
//   scale:  "5 km",
//   title:  "Fleet",
//   sub:    "Logistics optimization",
//   cap:    ["Which machine, which field, when", "Fewest empty trips"],
//   clip:   "fleet_logistics.mp4",
//   credit: "Clip: Sillerkiil, Wikimedia Commons, CC BY-SA 4.0. Cut, cropped.",
// });

rung({
  scale:  "50 km",
  title:  "Region",
  sub:    "Satellite time series",
  cap: `
    A satellite measures the greenness of each *field* (NDVI).

    Drought of 2018, south of Leipzig: Deviation from the three
    preceding years.

    Models trained on such series forecast harvest dates.
  `,
  clip:   "leipzig_ndvi.mp4",
  credit: "Clip: J.-B. Pleynet, Sentinel Hub custom scripts, CC BY-SA 4.0. Copernicus Sentinel-2 data, OpenStreetMap. Cut, cropped.",
});

// rung({ scale: "12 742 km", title: "Planet", cap: "A global ensemble forecast", qr: "AI weather" });

rung({
  scale:  "400 km up",
  title:  "Orbit",
  sub:    "Roots in simulated microgravity",
  cap: `
    Roots orient their growth by gravity. How do they grow without it?

    The rotating machine simulates microgravity; Moon and Mars gravity
    are targets.

    *Root* segmentation quantifies length and direction.
  `,
  clip:   "rpm_roots.mp4",
  credit: "RPM after Core Electronics, CC BY-NC-SA 4.0, our render. Roots: RootDetector sample, soil not regolith. Mask added.",
});

closing({
  title: "Your turn",
  text: [
    "Take one capability off this ladder onto your own problem, in your own domain.",
    "Contribute to the project through your course work: Labelling, domain knowledge, running the experiment.",
  ],
});
