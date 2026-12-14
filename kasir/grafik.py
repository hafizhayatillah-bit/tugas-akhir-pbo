"""
grafik.py
=========
Grafik penjualan (Altair) dengan gaya yang mengikuti palet aplikasi.
Setiap grafik hanya satu seri -> satu warna (Kombu), tanpa legenda.
"""

import altair as alt

from kasir.utils import format_rupiah

KOMBU = "#354024"
MOSS = "#889063"
TEKS = "#7A6E55"
GRID = "#E6DCC9"
FONT = "Manrope"


def _gaya(chart: alt.Chart, tinggi: int) -> alt.Chart:
    return (
        chart.properties(height=tinggi, background="transparent", padding={"left": 2, "right": 8, "top": 10, "bottom": 2})
        .configure_view(stroke=None)
        .configure_axis(
            labelFont=FONT, labelColor=TEKS, labelFontSize=11, labelPadding=8,
            titleFont=FONT, title=None, domain=False, ticks=False,
            gridColor=GRID, gridDash=[2, 4], gridWidth=1,
        )
        .configure_axisX(grid=False, labelAngle=0)
    )


def _sumbu_rupiah() -> alt.Axis:
    # 1.250.000 -> "1,3 jt"; 800.000 -> "800 rb"
    return alt.Axis(
        tickCount=4,
        labelExpr="datum.value >= 1000000 ? replace(format(datum.value / 1000000, '.1f'), '.', ',') + ' jt'"
                  " : datum.value >= 1000 ? format(datum.value / 1000, '.0f') + ' rb' : datum.value",
    )


def grafik_pendapatan(harian: list) -> alt.Chart:
    """Area + garis pendapatan harian, dengan crosshair & tooltip saat hover."""
    data = [dict(h, label_rp=format_rupiah(h["pendapatan"])) for h in harian]
    dasar = alt.Chart(alt.Data(values=data)).encode(
        x=alt.X("tanggal:T", axis=alt.Axis(format="%d %b", tickCount=6)),
    )
    hover = alt.selection_point(nearest=True, on="pointerover", fields=["tanggal"],
                                empty=False, clear="pointerout")
    area = dasar.mark_area(
        line={"color": KOMBU, "strokeWidth": 2},
        interpolate="monotone",
        color=alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0, stops=[
            alt.GradientStop(color="rgba(53,64,36,0.02)", offset=0),
            alt.GradientStop(color="rgba(53,64,36,0.28)", offset=1),
        ]),
    ).encode(y=alt.Y("pendapatan:Q", axis=_sumbu_rupiah()))
    garis_hover = dasar.mark_rule(color=MOSS, strokeWidth=1, strokeDash=[3, 3]).encode(
        opacity=alt.condition(hover, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("tanggal:T", title="Tanggal", format="%d %B %Y"),
                 alt.Tooltip("label_rp:N", title="Pendapatan"),
                 alt.Tooltip("transaksi:Q", title="Transaksi")],
    ).add_params(hover)
    titik = dasar.mark_point(filled=True, size=70, color=KOMBU, stroke="#FBF7F0", strokeWidth=2).encode(
        y="pendapatan:Q", opacity=alt.condition(hover, alt.value(1), alt.value(0)),
    )
    return _gaya(area + garis_hover + titik, 250)


def grafik_jam(per_jam: list) -> alt.Chart:
    """Jumlah transaksi per jam (jam ramai)."""
    hover = alt.selection_point(on="pointerover", clear="pointerout", empty=False, fields=["jam"])
    chart = alt.Chart(alt.Data(values=per_jam)).mark_bar(
        cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color=KOMBU, size=14,
    ).encode(
        x=alt.X("jam:O", sort=None, axis=alt.Axis(labelExpr="substring(datum.value, 0, 2)")),
        y=alt.Y("transaksi:Q", axis=alt.Axis(tickCount=4)),
        opacity=alt.condition(hover, alt.value(1), alt.value(0.78)),
        tooltip=[alt.Tooltip("jam:N", title="Jam"), alt.Tooltip("transaksi:Q", title="Transaksi")],
    ).add_params(hover)
    return _gaya(chart, 220)


def grafik_metode(per_metode: list) -> alt.Chart:
    """Bar horizontal porsi tiap metode pembayaran, dengan label persen."""
    data = [dict(m, label=f"{m['persen']:.0%}") for m in per_metode]
    dasar = alt.Chart(alt.Data(values=data)).encode(
        y=alt.Y("metode:N", sort=None, axis=alt.Axis(labelFontSize=12, labelColor="#2B2312", labelFontWeight=600)),
        x=alt.X("transaksi:Q", axis=None, scale=alt.Scale(domainMax=max((m["transaksi"] for m in data), default=1) * 1.25)),
    )
    batang = dasar.mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4, color=KOMBU, size=18).encode(
        tooltip=[alt.Tooltip("metode:N", title="Metode"), alt.Tooltip("transaksi:Q", title="Transaksi"),
                 alt.Tooltip("label:N", title="Porsi")],
    )
    label = dasar.mark_text(align="left", dx=8, font=FONT, fontWeight=700, color="#2B2312").encode(text="label:N")
    return _gaya(batang + label, 170).configure_axisY(grid=False)
