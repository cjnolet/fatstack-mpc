The current execution preparation is `AUDIO-SOURCE-PREPARATION-v2.json`.
The first preparation and manifest remain unchanged as historical source work.
There has been no H3 audio, input construction or reference execution.

The metadata schema check found that the two negative-Gain silent-first
fixtures have parameter events, so inferring their mandatory word guards only
from an empty event list or a long macro omitted those flags. The first failed
check and its exact source are retained in `metadata-schema-attempt1/`.
`KNOWN-994-v2.json` adds the two explicitly required word-preservation flags;
the original994 records, inputs, references, H2 outputs, targets and metrics are
otherwise retained. The corrected metadata-only schema check passes all1042
known/planned row schemas. No audio or numerical graph was tested or changed.

The final mean reducer also explicitly retains automation subsets grouped by
rate, history, block, case and their joint tuple, both across panels and for the
original known930 automation subset. These checks require nonincrease relative
to H2; no historical strict-mean gate is reused. All prospective individual
and complete-word requirements remain as originally requested.
