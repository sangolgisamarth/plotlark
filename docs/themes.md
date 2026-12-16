# Themes and styling

Themes: `default` (Matplotlib's own look), `whitegrid` (default), `darkgrid`, `dark`, `ticks`, `minimal`, `midnight`
(dark), plus `white`. Palettes: any Seaborn/Matplotlib palette name, a list of colours, or the built-ins
`okabe_ito` (colour-blind safe) and `midnight`.

Themes are applied inside a context, so they never change global Matplotlib settings.

Styling settings: `figsize title xlabel ylabel font_scale font_family context grid legend legend_loc rotate_x
xlim ylim logx logy figure_background axes_background despine bar_labels`. Marker style, line style and
transparency are native options: `marker="o"`, `linestyle="--"`, `alpha=0.5`. Annotations: use the returned `Axes`.
