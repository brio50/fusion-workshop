{%- comment -%} Light: workshop.scss; dark: dark.scss, both in _sass/color_schemes/. No // comments here: the theme puts the page on one line. {%- endcomment -%}
document.documentElement.dataset.theme === "dark"
  ? { theme: "base", themeVariables: { darkMode: true, background: "#211913", primaryColor: "#33271e", primaryBorderColor: "#e8ae6c", primaryTextColor: "#f8f2e9", lineColor: "#dccfbf", edgeLabelBackground: "#211913" } }
  : { theme: "base", themeVariables: { background: "#ffffff", primaryColor: "#f8f2e9", primaryBorderColor: "#a8743f", primaryTextColor: "#3b2618", lineColor: "#4e4138", edgeLabelBackground: "#ffffff" } }
