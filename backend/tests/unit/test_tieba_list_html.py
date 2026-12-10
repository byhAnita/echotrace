"""Thread rows from archived Tieba list pages, one trimmed fixture per layout.

The fixtures copy the structure of real Wayback captures of the forum list
(2008 to 2017) with titles and user names replaced by placeholders.
"""

from __future__ import annotations

import pytest

from echotrace.sources.base import ParseError
from echotrace.sources.tieba.list_html import ListRow, decode_html, parse_list

PINNED = "\u7f6e\u9876"  # the old list's "pinned" tag
GOOD = "\u7cbe\u54c1"  # the old list's "featured" tag

# 2008-01: rows written by a script call, so the <tr> tags do not even open.
TABLE_2008_01 = f"""<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=gb2312"></head>
<body><table id="tbl">
<tr bgcolor="#eeeeee"><td>clicks</td><td>replies</td><td>title</td><td>author</td><td>last</td></tr>
<script>c(1);</script>
<td class="d">&nbsp;&nbsp;1843</td>
<td class="d">50</td>
<td class="s">
<a class=t href="/f?kz=310288961" target=_blank > title one</a>[<font class="red">{GOOD}</font>]
&nbsp;[<font class="red">{PINNED}</font>]&nbsp;</td>
<td class="u"><a href="http://passport.baidu.com/?un=user">user</a></td>
</tr><script>c(2);</script>
<td class="d">&nbsp;&nbsp;86466</td>
<td class="d">24553</td>
<td class="s">
<a class=t href="/f?kz=296187923" target=_blank > title two</a>[<font class="red">{GOOD}</font>]
&nbsp;</td>
</tr></table>
<div class="mod"><ul class="ls"><li>
<a href="http://tieba.baidu.com/f?kz=307298868&frs=tbkd_2">sidebar</a></li></ul></div>
</body></html>"""

# 2008-09 to 2009: table#tbList with real rows.
TABLE_2008 = f"""<html><head><meta charset="gbk"></head><body>
<table id="tbList"><thead><tr><td>clicks</td><td>replies</td><td>title</td></tr></thead><tbody>
<tr><td>933</td><td>49</td><td class="s">
<a href="/f?kz=495470189" target=_blank > title a </a>[<font class="red">{PINNED}</font>]</td>
</tr>
<tr class="tbl_alt"><td>10908</td><td>-</td><td class="s">
<a href="/f?kz=494430074"> title b </a></td></tr>
</tbody></table>
<a href="http://tieba.baidu.com/f?kz=492181484" target="_blank">sidebar</a>
</body></html>"""

# 2010-04 to 2011: table#thread_list_table, links to /f?kz= and later /p/. A site-wide
# notice (seen 2011-10) sits in the list with an absolute link: not a thread of this forum.
TABLE_2011 = f"""<html><head><meta charset="gbk" /></head><body>
<div id="thread_list"><table id="thread_list_table"><tbody>
<tr tid="1165377806" replay="14"><td nowrap>470</td><td nowrap>14</td>
<td class="thread_title"><a href="/p/1165377806" target="_blank">title c</a>
[<span class="red">{GOOD}</span>] [<span class="red">{PINNED}</span>]</td></tr>
<tr tid="563510382"><td>60702</td><td>14913</td>
<td class="thread_title"><a href="/f?kz=563510382" target="_blank">title d</a></td></tr>
<tr><td nowrap>--</td><td nowrap>--</td><td class="thread_title">
<a href="http://tieba.baidu.com/p/1227724880" target="_blank">site-wide notice</a>
[<span class="red">notice</span>]</td>
</tr>
</tbody></table></div></body></html>"""

# 2012: li[data-field]; pinned threads in ul.th_top.
LI_2012 = """<html><head><meta charset="gbk"></head><body>
<ul class="th_list th_top">
<li class="" data-field="{&quot;id&quot;:203301580,&quot;reply_num&quot;:38288}">
<a href="/p/203301580" class="th_tit j_th_tit">title e</a></li></ul>
<ul class="th_list"><li class="h" data-field="{&quot;id&quot;:1733474519,&quot;reply_num&quot;:10}">
<a href="/p/1733474519" class="th_tit j_th_tit">title f</a></li>
<li data-field="{&quot;forum&quot;:1}">not a thread row</li></ul>
</body></html>"""

# 2016 onward: li.j_thread_list, pinned ones with class thread_top; sometimes shipped
# inside an HTML comment that a script unpacks.
LI_2016 = """<html><head><meta charset="UTF-8"></head><body>
<ul id="thread_list">
<li class=" j_thread_list thread_top j_thread_list clearfix"
 data-field='{"id":4594100226,"reply_num":19}'>
<a href="/p/4594100226" class="j_th_tit ">title g</a></li>
<li class=" j_thread_list clearfix" data-field='{"id":4857119514,"reply_num":2}'>
<a href="/p/4857119514" class="j_th_tit ">title h</a></li></ul>
<code><!--<ul><li class=" j_thread_list clearfix" data-field='{"id":4850030576,"reply_num":69}'>
<a href="/p/4850030576" class="j_th_tit ">title i</a></li></ul>--></code>
</body></html>"""


def gbk(html: str) -> bytes:
    return html.encode("gbk")


@pytest.mark.parametrize(
    ("body", "want"),
    [
        (
            gbk(TABLE_2008_01),
            [
                ListRow(310288961, "title one", 50, True),
                ListRow(296187923, "title two", 24553, False),
            ],
        ),
        (
            gbk(TABLE_2008),
            [ListRow(495470189, "title a", 49, True), ListRow(494430074, "title b", None, False)],
        ),
        (
            gbk(TABLE_2011),
            [ListRow(1165377806, "title c", 14, True), ListRow(563510382, "title d", 14913, False)],
        ),
        (
            gbk(LI_2012),
            [ListRow(203301580, "title e", 38288, True), ListRow(1733474519, "title f", 10, False)],
        ),
        (
            LI_2016.encode("utf-8"),
            [
                ListRow(4594100226, "title g", 19, True),
                ListRow(4857119514, "title h", 2, False),
                ListRow(4850030576, "title i", 69, False),
            ],
        ),
    ],
    ids=["2008-01-script-rows", "2008-tbList", "2011-thread_list_table", "2012-li", "2016-li"],
)
def test_every_layout_yields_its_list_rows_and_nothing_from_the_sidebar(
    body: bytes, want: list[ListRow]
) -> None:
    assert parse_list(body) == want


def test_a_thread_listed_twice_is_one_row() -> None:
    twice = LI_2016.replace("4857119514", "4594100226")
    assert [r.tid for r in parse_list(twice.encode())] == [4594100226, 4850030576]


def test_a_page_without_list_rows_is_an_error_not_an_empty_list() -> None:
    with pytest.raises(ParseError):
        parse_list(b'<html><head><meta charset="gbk"></head><body>busy</body></html>')


def test_a_page_declared_gb2312_keeps_its_gbk_only_characters() -> None:
    # U+92BA is in GBK but not in GB2312; old Tieba pages declared gb2312 and used GBK.
    page = '<meta charset="gb2312"><p>\u92ba</p>'.encode("gbk")
    assert "\u92ba" in decode_html(page)
