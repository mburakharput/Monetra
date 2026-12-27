import QtQuick

Canvas {
    id: icon
    property string name: "home"
    property color strokeColor: "#a1aec3"
    width: 20
    height: 20
    antialiasing: true

    onNameChanged: requestPaint()
    onStrokeColorChanged: requestPaint()
    onWidthChanged: requestPaint()
    onHeightChanged: requestPaint()

    onPaint: {
        const ctx = getContext("2d")
        ctx.reset()
        const s = Math.min(width, height) / 24.0
        ctx.scale(s, s)
        ctx.strokeStyle = strokeColor
        ctx.fillStyle = strokeColor
        ctx.lineWidth = 1.85
        ctx.lineCap = "round"
        ctx.lineJoin = "round"

        function rrect(x, y, w, h, r) {
            ctx.beginPath()
            ctx.moveTo(x + r, y)
            ctx.lineTo(x + w - r, y)
            ctx.quadraticCurveTo(x + w, y, x + w, y + r)
            ctx.lineTo(x + w, y + h - r)
            ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
            ctx.lineTo(x + r, y + h)
            ctx.quadraticCurveTo(x, y + h, x, y + h - r)
            ctx.lineTo(x, y + r)
            ctx.quadraticCurveTo(x, y, x + r, y)
            ctx.closePath()
            ctx.stroke()
        }

        if (name === "home") {
            ctx.beginPath()
            ctx.moveTo(3, 10.5)
            ctx.lineTo(12, 3.2)
            ctx.lineTo(21, 10.5)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(5.5, 9.5)
            ctx.lineTo(5.5, 20)
            ctx.lineTo(18.5, 20)
            ctx.lineTo(18.5, 9.5)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(9.5, 20)
            ctx.lineTo(9.5, 14)
            ctx.lineTo(14.5, 14)
            ctx.lineTo(14.5, 20)
            ctx.stroke()
        } else if (name === "grid") {
            rrect(3.5, 3.5, 7, 7, 1.5)
            rrect(13.5, 3.5, 7, 7, 1.5)
            rrect(3.5, 13.5, 7, 7, 1.5)
            rrect(13.5, 13.5, 7, 7, 1.5)
        } else if (name === "banknote") {
            rrect(2.5, 6, 19, 12, 2.2)
            ctx.beginPath()
            ctx.arc(12, 12, 2.6, 0, Math.PI * 2)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(6, 12)
            ctx.lineTo(6.6, 12)
            ctx.moveTo(17.4, 12)
            ctx.lineTo(18, 12)
            ctx.stroke()
        } else if (name === "coins") {
            ctx.beginPath()
            ctx.arc(9.5, 9.5, 6, 0, Math.PI * 2)
            ctx.stroke()
            ctx.beginPath()
            ctx.arc(15, 15, 5.5, -Math.PI * 0.4, Math.PI * 0.9, false)
            ctx.stroke()
            ctx.beginPath()
            ctx.arc(15, 15, 5.5, Math.PI * 0.9, Math.PI * 1.6, false)
            ctx.stroke()
        } else if (name === "flag") {
            ctx.beginPath()
            ctx.moveTo(5, 21)
            ctx.lineTo(5, 4)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(5, 4.5)
            ctx.quadraticCurveTo(9, 3, 12, 4.5)
            ctx.quadraticCurveTo(15, 6, 19, 4.5)
            ctx.lineTo(19, 13.5)
            ctx.quadraticCurveTo(15, 15, 12, 13.5)
            ctx.quadraticCurveTo(9, 12, 5, 13.5)
            ctx.closePath()
            ctx.stroke()
        } else if (name === "globe") {
            ctx.beginPath()
            ctx.arc(12, 12, 8.8, 0, Math.PI * 2)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(3.4, 12)
            ctx.lineTo(20.6, 12)
            ctx.stroke()
            ctx.beginPath()
            ctx.ellipse(12, 12, 4.0, 8.8, 0, 0, Math.PI * 2)
            ctx.stroke()
        } else if (name === "scan") {
            const c = 4.5
            ctx.beginPath()
            // Top-left
            ctx.moveTo(3.5, 3.5 + c); ctx.lineTo(3.5, 3.5); ctx.lineTo(3.5 + c, 3.5)
            // Top-right
            ctx.moveTo(20.5 - c, 3.5); ctx.lineTo(20.5, 3.5); ctx.lineTo(20.5, 3.5 + c)
            // Bottom-left
            ctx.moveTo(3.5, 20.5 - c); ctx.lineTo(3.5, 20.5); ctx.lineTo(3.5 + c, 20.5)
            // Bottom-right
            ctx.moveTo(20.5 - c, 20.5); ctx.lineTo(20.5, 20.5); ctx.lineTo(20.5, 20.5 - c)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(7, 12); ctx.lineTo(17, 12)
            ctx.stroke()
        } else if (name === "star") {
            ctx.beginPath()
            for (let i = 0; i < 10; i++) {
                const a = -Math.PI / 2 + i * Math.PI / 5
                const r = i % 2 === 0 ? 8.8 : 4.0
                const x = 12 + r * Math.cos(a)
                const y = 12 + r * Math.sin(a)
                if (i === 0) ctx.moveTo(x, y)
                else ctx.lineTo(x, y)
            }
            ctx.closePath()
            ctx.stroke()
        } else if (name === "trend") {
            ctx.beginPath()
            ctx.moveTo(3, 17)
            ctx.lineTo(9.5, 10.5)
            ctx.lineTo(13.5, 14.5)
            ctx.lineTo(20.5, 7)
            ctx.stroke()
            ctx.beginPath()
            ctx.moveTo(15.5, 7)
            ctx.lineTo(20.5, 7)
            ctx.lineTo(20.5, 12)
            ctx.stroke()
        } else if (name === "bars") {
            ctx.beginPath()
            ctx.moveTo(3, 20); ctx.lineTo(21, 20)
            ctx.stroke()
            rrect(5, 12, 3.2, 8, 0.8)
            rrect(10.4, 7.5, 3.2, 12.5, 0.8)
            rrect(15.8, 4.5, 3.2, 15.5, 0.8)
        } else if (name === "settings") {
            ctx.beginPath()
            ctx.arc(12, 12, 3.0, 0, Math.PI * 2)
            ctx.stroke()
            ctx.beginPath()
            const teeth = 8
            for (let i = 0; i < teeth * 2; i++) {
                const a = i * Math.PI / teeth - Math.PI / 16
                const r = (i % 2 === 0) ? 8.8 : 6.6
                const x = 12 + r * Math.cos(a)
                const y = 12 + r * Math.sin(a)
                if (i === 0) ctx.moveTo(x, y)
                else ctx.lineTo(x, y)
            }
            ctx.closePath()
            ctx.stroke()
        }
    }
}
