#!/bin/sh
# Render the authors' individual figure panels without altering the data.
# Requires Poppler (pdftoppm). Pass the folder containing the two arXiv PDFs.
# fmt.pdf = https://arxiv.org/pdf/2510.05926v1
# uit.pdf = https://arxiv.org/pdf/2209.14977v4
set -eu
pdfs=${1:?Pass the folder containing fmt.pdf and uit.pdf}
assets=$(cd "$(dirname "$0")/.." && pwd)
out="$assets/imaging"
originals="$assets/../../template/RuchiUCI/images"
mkdir -p "$out"

# Legacy EIT results. Use the same plot window in all six original PDFs.
eit() {
    pdftoppm -singlefile -png -r 144 -x 238 -y 64 -W 684 -H 684 \
        "$originals/ell_case2_$1-eps-converted-to.pdf" "$out/eit-$2"
}
eit 0 target
eit d0_N1 one
eit d0_N10 ten
eit d0_N20 twenty
eit d10_N20 noise10
eit d20_N20 noise20

# Coordinates below are measured on 144 dpi reference pages. Render the
# original panels at a higher resolution for readers opening them separately.
panel() {
    file=$1 page=$2 name=$3 scale=$4
    pdftoppm -f "$page" -l "$page" -singlefile -png -r "$((144*scale))" \
        -x "$(($5*scale))" -y "$(($6*scale))" -W "$(($7*scale))" -H "$(($8*scale))" \
        "$pdfs/$file.pdf" "$out/$name"
}

# Warm-basis paper, Figs. 1, 2 and 13. Experimental phantom, first column.
panel fmt 2 fmt-scanner 2 135 180 752 380
panel fmt 5 fmt-network 2 144 184 740 430
panel fmt 19 fmt-target 3 244 222 204 142
panel fmt 19 fmt-unet 3 244 372 204 142
panel fmt 19 fmt-fhybr 3 244 528 204 142
panel fmt 19 fmt-wbipm 3 244 670 204 142

# Transformer paper, Fig. 5 inputs, Fig. 6(a,c,j), Fig. 7 attention head.
panel uit 22 field-1 3 245 165 171 171
panel uit 22 field-2 3 432 165 171 171
panel uit 22 field-3 3 619 165 171 171
panel uit 22 target 4 239 495 131 131
panel uit 22 unet-output 4 545 495 131 131
panel uit 22 uit-output 4 851 675 131 131
panel uit 23 uit-attention 3 224 296 778 194

# Figs. 9(e,f) and 10(e,f), two feature channels on the 32 x 32 grid.
panel uit 29 unet-feature-1 4 743 464 117 117
panel uit 29 unet-feature-2 4 870 464 117 117
panel uit 29 uit-feature-1 4 743 920 117 117
panel uit 29 uit-feature-2 4 870 920 117 117
