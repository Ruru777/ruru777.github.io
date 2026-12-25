# Ruchi Guo | Computational Mathematics

Open [index.html](index.html) directly in a browser. The site uses relative links and local assets. To publish it on a static web host, copy `index.html`, `style.css`, `main.js` and the entire `assets/` folder together.

## Updating the page

Edit the text and links in [index.html](index.html). No build step is needed.

If you change `style.css` or `main.js`, update the corresponding `?v=` value in `index.html` so browsers fetch the revised file.

* Add a publication by copying a list item inside `paper-list`. Each research area and the combined view show the first five matching papers. “Show more papers” reveals the rest of the selected list.
* Use `learning` for scientific machine learning, including operator learning and the Learning-Automated finite element paper. Use `optimization` for transformed primal–dual methods and the inexact projected preconditioned gradient paper. These entries have a single category. The older shape optimization paper uses both `finite-elements` and `optimization`.
* Each plot in the homepage illustration links to a matching `area-…` article in Research Areas. Each “Learn more” link opens the corresponding article in `topic-notes`. Keep the latter article’s ID consistent with the publication filter value.
* List Sichuan University courses by term, newest first. The “See earlier courses” link opens the `details` element containing the previous institutions.
* The affiliation appears in the introduction, biography, contact area and page description. The email copy button reads the address directly from the footer link.

## Content sources

The selected publications were checked against [Ruchi Guo’s Google Scholar profile](https://scholar.google.com/citations?user=eY4X2UYAAAAJ&hl=en&pagesize=100). The 2024 Joint Mathematics Meetings entry is identified as a conference presentation. The Guo–Zou entry links the [original 2025 title](https://arxiv.org/abs/2506.03671v1) and the [retitled 2026 extended version](https://arxiv.org/abs/2506.03671v2) together. For the Fenchel–Rockafellar paper, the list keeps the 2025 preprint date and links to the [2026 acceptance record](https://webapps.math.uci.edu/~chenlong/DualTPD.html). The [TPDv journal article](https://webapps.math.uci.edu/~chenlong/TPDv.html) uses the year of the journal issue.

The biography, course history and earlier papers draw on the supplied CUHK and UC Irvine site files and the January 2022 WordPress export. The portrait comes from `photo.jpeg`. The CNN diagram and shape optimization plot come from `template/Ruchicuhk/imagesJPG/`.

* [Sichuan University workshop](https://tianyuan.scu.edu.cn/portal/article/index/id/1588/cid/6.html) and [academic biography at SWUFE](https://math.swufe.edu.cn/info/1089/24431.htm) for the affiliation, contact and appointments.
* [SIAM author record](https://epubs.siam.org/doi/10.1137/22M1505360) for the ORCID link.
* [SIAM](https://doi.org/10.1137/24M1667245), [Journal of Computational Physics](https://doi.org/10.1016/j.jcp.2026.115103), [Neural Networks](https://pubmed.ncbi.nlm.nih.gov/42214933/) and [arXiv](https://arxiv.org/abs/2612.13393) for recent work. Each entry in the selected list links to its own record.
* The formal English job title is omitted because academic sources use different titles. The site identifies the school and university.

## Scientific machine learning figures

The Inverse problems and Transformer tabs share one research area. Direct links ending in `#inverse` or `#transformer` open the corresponding tab. The controls switch between previously computed results. The plots open as local images and require no network connection or model inference.

The EIT setup diagram is [Figure 1 from Zhang et al. (2022)](https://www.frontiersin.org/journals/bioengineering-and-biotechnology/articles/10.3389/fbioe.2022.1019531/full#F1), *Advances of deep learning in electrical impedance tomography image reconstruction*, Frontiers in Bioengineering and Biotechnology 10, 1019531. © Zhang, Tian, Liu, Ye, Fu, Shi, Liu and Xu. The [original WebP](https://www.frontiersin.org/files/Articles/1019531/xml-images/fbioe-10-1019531-g001.webp) is stored unchanged as `assets/imaging/eit-setup.webp` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the source and license links with the figure.

* **EIT.** The target and five deep direct sampling reconstructions come from the original `ell_case2` PDFs in `template/RuchiUCI/images/`. Each measurement pair consists of an applied boundary current and its measured voltage. The [paper by Guo and Jiang](https://arxiv.org/pdf/2009.08024#page=8) describes the convolutional network.
* **FMT.** The [warm-basis paper](https://arxiv.org/pdf/2510.05926#page=19) by Guo, Jiang, Jin, Ren and Zhang (2025) supplies the experimental silicone phantom and three reconstructions in Figure 13. Figures 1 and 2 show the scanner setup and Attention U-Net. The experimental section cites [Gao et al.](https://doi.org/10.1109/TBME.2023.3336334) for the scanner.
* **Transformer.** [Figure 7 in Guo, Cao and Chen, ICLR 2023](https://arxiv.org/pdf/2209.14977#page=23) shows a single mesh-normalized attention head. The three harmonic fields come from Figure 5, the target and three-channel predictions from Figure 6(a,c,j), and the two example channels from Figures 9(e,f) and 10(e,f). The feature maps are intermediate activations. The authors provide [code for the experiments](https://github.com/scaomath/eit-transformer).
* **Frequency bootstrapping.** [Theorem 2](https://arxiv.org/pdf/2209.14977#page=7) describes how attention can represent higher spatial frequencies under the paper’s assumptions. The comparison uses [Figures 9 and 10](https://arxiv.org/pdf/2209.14977#page=29) to illustrate spatial variation on the same 32 × 32 grid. Changing the model updates the feature maps, prediction and caption while keeping the inputs and target fixed.

The panels in `assets/imaging/` are rendered from those source figures, with individual panels separated for the comparisons. To regenerate them, keep the original site templates in place and install Poppler. Save [the FMT PDF](https://arxiv.org/pdf/2510.05926v1) as `fmt.pdf` and [the Transformer PDF](https://arxiv.org/pdf/2209.14977v4) as `uit.pdf` in the same folder. From `new-webpage`, run `sh assets/codes/render_learning_figures.sh /path/to/pdf-folder`.

## Optimization

The [TPDv presentation](assets/TPD.pdf) by Ruchi Guo (July 2, 2024) is the source for the Optimization panel. Slides 2–3 give the equality-constrained problem, its saddle-point formulation and the optimality conditions. Slide 18 compares standard and transformed primal–dual flow for the scalar example with `f(u) = 0.15u²`, `B = −1` and `g = 0`. The bar charts use the coarsest and finest Darcy–Forchheimer cases from slide 36 and the largest ferromagnetism case from slide 48. The labels TPDv and TPD follow the two respective tables. These are measurements from those experiments.

[The GIF](assets/optimization/primal-dual.gif) combines both embedded animations at their original 10 frames per second. The green trajectory holds at frame 27 while the red trajectory continues through frame 251. The final comparison stays visible for an extra 1.5 seconds before the loop restarts. The iteration counts in the bar chart come from a separate PDE experiment.

Open `index.html#optimization` for a direct link. The GIF plays when the panel opens, except when reduced motion is enabled. The playback button switches between the animation and a [still of the complete trajectories](assets/optimization/primal-dual.png).

To regenerate both files, install `pypdf`, `numpy` and `Pillow`, then run `python3 assets/codes/extract_tpd.py` from `new-webpage`. The script reads the numbered frame images directly from the original slide, stabilizes the background colors and encodes a shared GIF palette.

## Finite element figures

### Unfitted meshes

The [duck and its cut cells](assets/unfitted-duck.png) are generated by [plot_duck.py](assets/codes/plot_duck.py). The example draws on [Guo and Zhang, Example 4 and Figure 11](https://arxiv.org/pdf/2004.08984#page=19). The paper reconstructs a scanned duck from a point cloud. Here, smooth combinations of ellipsoids define a new duck-shaped interface. The script uses no source images, point clouds or external meshes.

To regenerate the figure from the `new-webpage` directory, run

```sh
python3 -m pip install numpy numba "pillow>=9.1"
python3 assets/codes/plot_duck.py
```

The script writes `assets/unfitted-duck.png` at 2000 × 900 pixels. Both views use the same camera. The right view shows cells in which the sampled level set changes sign. The default 16³ grid uses ten subdivisions per cell edge to resolve the bill and detects 442 cut cells. To try a finer grid while keeping the website image, run `python3 assets/codes/plot_duck.py --cells 32 --output duck-32.png`. A standalone copy of the script saves the PNG beside itself by default.

### Polygonal meshes

The [2D section](assets/polygonal-duck.png) and [3D cutaway](assets/polyhedral-duck.png) use the same implicit duck as the unfitted example. Keep [plot_polygonal_duck.py](assets/codes/plot_polygonal_duck.py) and [plot_duck.py](assets/codes/plot_duck.py) in the same directory. The second file supplies the geometry and lighting. No extra packages or input images are needed.

From `new-webpage`, run `python3 assets/codes/plot_polygonal_duck.py` to generate both 1100 × 990 PNGs. To save larger copies separately, add `--width 2000 --output-dir previews`.

The script finds where the duck's surface crosses grid edges by bisection. In the center section, 133 squares remain intact and 76 become boundary polygons. The 3D view cuts through the near wing to expose the cell faces. The script triangulates the outer surface of the cut cells and uses a depth buffer to hide the far side. Green marks intact squares and orange marks clipped faces in both views.

### Earlier figures kept for reference

The earlier foam and VEMcomp figures remain in the assets folder. The webpage now displays the generated duck plots. The earlier figures were rendered as PNGs, cropped to their bounds, and otherwise unchanged. Retain the credits and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) links if you use them again.

* [Foam geometry and Cartesian grid](assets/unfitted-foam.png) — Roman Sartorti and Alexander Düster, *Data transfer within a finite cell remeshing approach applied to large deformation problems*, [Figure 13 on PDF page 13](assets/papers/sartorti-duester.pdf#page=13), © the authors 2024. DOI `10.1007/s00466-024-02486-0`. Source from the [TU Hamburg repository](https://tore.tuhh.de/entities/publication/5c9dd85a-ad6b-4280-a581-364666f8132c/).
* [Polygonal mesh](assets/polygonal.png) and [polyhedral cutaway](assets/polyhedral.png) — Massimo Frittelli, Anotida Madzvamuse and Ivonne Sgura, *VEMcomp*, [Figure 3 on PDF page 9](assets/papers/vemcomp.pdf#page=9) and [Figure 4 on PDF page 11](assets/papers/vemcomp.pdf#page=11), © the authors 2024. DOI `10.1007/s11075-024-01919-4`. Source provided by the National Library of Medicine, [PMC12174232](https://pmc.ncbi.nlm.nih.gov/articles/PMC12174232/) via the [PMC Open Data collection](https://registry.opendata.aws/ncbi-pmc/).

The `assets/papers/` folder contains unmodified CC BY 4.0 copies of the Sartorti–Düster and VEMcomp papers. These copies were retrieved on December 25, 2026 and do not update automatically. If you replace a PDF, check that the page numbers in the links still match the figures.

The interactive comparison in `main.js` illustrates the geometry of a moving interface, without solving a PDE. The discussion draws on Guo and collaborators’ work on [unfitted meshes in two dimensions](https://arxiv.org/abs/2103.04582) and [immersed virtual elements in three dimensions](https://arxiv.org/abs/2202.09987).

## Design and illustration

The layout takes inspiration from [Pavlo Plakhotia’s scientific work landing page on Alamy](https://www.alamy.com/scientific-work-landing-page-vector-template-modern-science-and-technology-website-homepage-interface-idea-with-flat-illustration-professional-study-web-banner-webpage-cartoon-concept-image330413325.html). No stock artwork is included. The geometric logo, line pattern and three topic illustrations are local SVGs. DM Sans and Montserrat are supplied with their SIL Open Font Licenses under `assets/fonts/`.

The built-in image generation tool edited the [original illustration](assets/mathematics.png) to create the [current whiteboard scene](assets/mathematics-ai.png). The [laptop animation](assets/optimization/laptop.svg) shows gradient descent on a quadratic function. It loops every five seconds. Visitors who prefer reduced motion see the completed path.

Both images use the same 1254 × 1254 canvas. The `.scene-art` wrapper crops them together with the three plot links. If a plot moves in a future illustration, adjust its `.plot-link` percentages in `style.css` relative to the full square. If the laptop moves, also update the transform in `laptop.svg`.

The [MP4](exports/mathematics.mp4) and [still image](exports/mathematics.png) combine both layers for use outside the website. The page loads only the two assets above.

### Illustration edit prompt

```text
Use case: precise-object-edit
Asset type: square hero illustration for a professor's computational mathematics homepage.
Input image: the full square office illustration is the edit target. Edit it in place, matching its crisp, polished vector illustration style and full-bleed square framing.
Remove the entire man, his hand and pen, legs, shoes and his shadow. Restore the uninterrupted whiteboard, wall and floor behind him. Absolutely no people. Erase the top PDE equation and the entire upper-right contour plot including its axes. Leave breathing space along the top. Keep the beautiful two-peaked triangular FEM surface and x, y, z axes on the LEFT, just 15 percent smaller in width and height than originally, re-centered over the same lower annotations. Preserve the blue triangle, “K ∈ 𝒯ₕ” and the finite element expansion “uₕ(x) = ∑ᵢ₌₁ᴺ Uᵢ φᵢ(x)” underneath, as in the original.
In the open RIGHT half of the whiteboard draw one beautiful, clear feedforward neural network diagram, centered vertically alongside the mesh. Four neat vertical layers of round nodes (3, 5, 5, 2), evenly spaced; fine clean straight navy-blue connection lines only between adjacent layers, behind the nodes. Crisp filled colored circles in blue, turquoise and coral, each layer a single color. Make this diagram substantial and balanced with the surface, with a clear gap between them, no text or title. Keep the small yellow handwritten sticky note, repositioned to the bottom right of the whiteboard below the network with no overlap. Keep tray and markers.
On the desk make the laptop screen entirely blank pale white, clean from bezel to bezel, ready for a motion graphic to be composited later. Keep its dark frame and keyboard. Move the laptop just slightly right so its left edge starts at about 7% of canvas width for a safe margin, and give the book stack room. Make the books slightly wider as needed, with three exact perfectly legible titles in elegant white italic lettering: top blue spine “Numerical PDEs”, middle teal spine “Artificial Intelligence”, bottom coral spine “Scientific Computing”. Check spelling carefully.
Preserve everything else: powder blue wall, thin blue frame, light wood desk, yellow cup, foreground chair, monstera plant and pot, blue floor. Same overall composition and scale. Keep objects crisp and clean. No other text, no new props, no logos, no additional plots, no UI, no margins.
```

### Original illustration prompt

Create one SQUARE flat vector editorial illustration of a computational mathematician presenting a numerical simulation in his bright study. This is only artwork for the right half of a science website, full bleed, edge to edge. No web page UI. Hand-crafted, beautiful, friendly, professional, crisp graphic shapes, precise delicate vector details, like a superb science magazine cover by a modern illustrator.
Composition: An airy pastel ice blue office wall fills the square. In the upper middle is a large wide landscape whiteboard with a very slim blue frame and subtle offset blue shadow, occupying x=16% to 91%, y=15% to 65%. The main dramatic, very legible figure on the board is a large stunning mathematically accurate 3D undulating smooth two-peaked mountain surface on x,y,z axes with a fine precise triangular finite element wireframe lattice, shaded in rich teal, turquoise and medium blue with warm golden yellow and coral orange summit like a numerical PDE heat map, in axonometric perspective. Above on the board one elegant handwritten equation in blue ink “−∇·(β∇u) = f”. Surround with a few small scientific details, e.g. a simple 2D contour drawing, two colored chalk markers and one yellow paper sticky.
One friendly slim adult Chinese male university professor in his 30s stands IN FRONT of the right side of the board, three-quarter profile facing LEFT, a soft smile, clean-shaven, neat short side-parted black hair with a high forehead, round black wire glasses, peach skin. Wearing a teal-blue rolled sleeve shirt with collar tucked into dark navy slim trousers, sneakers. His head sits at about x=78% y=31%. He confidently reaches towards the plot with a dark marker in one hand, looking at the plot. His other hand is relaxed. Show him head to foot and grounded in the room, the dominant human figure about 64 percent of the canvas height. Balanced forms, elegant natural proportions, expressive pose, simplified cartoon editorial face.
Foreground bottom left, a minimal desk with a slim pale wooden top, dark blue legs, an open blue laptop showing a small contour plot, a tidy stack of three blue/teal/coral textbooks and a yellow coffee mug, clean still life details. A leafy teal potted plant on the floor at far right. Thin horizontal blue floor and subtle blue contact shadows along bottom. Keep important content in the right 80% of this image, leftmost strip of office wall and edge of desk will be cropped by the website. The composition is compact, readable and layered, art fills the frame.
Style: sophisticated clean FLAT vector shapes with limited cel shading, fine graphic line work for math and details, minimal outlines, crisp edges. Palette of very light powder blue, deep ink navy, saturated azure blue, mint, sea teal, accent touches of warm apricot and coral. Light, airy and fresh. No gradients, no grain, no textures, no photorealism, no 3d rendering, no borders, no vignette, no extraneous words, no logos, no watermark, no white space around the illustration.
