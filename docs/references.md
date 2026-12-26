---
title: References
nav_order: 4
redirect_from: /reference/sources.html
---

# References

The sources cited in these docs. An entry's number and key link to the entry itself, so they can be copied as a link. What was tested in Fusion is in [Fusion Notes](developer-guide/fusion-notes.md).

{% for r in site.data.references %}
[**[{{ forloop.index }}] {{ r.key }}**](#{{ r.key | downcase }}){: #{{ r.key | downcase }} }<br>
{{ r.author }}, "[{{ r.title }}]({{ r.url }})," *{{ r.type }}*, {{ r.published }}, {{ r.date }}.
{% endfor %}
