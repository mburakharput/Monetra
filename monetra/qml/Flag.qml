import QtQuick
import QtQuick.Layouts
Item {
    id:flag
    required property string code
    Layout.preferredWidth: 40
    Layout.preferredHeight: 28
    Text {
        anchors.centerIn:parent
        text: /^[A-Z]{2}$/.test(flag.code)?String.fromCodePoint(127397+flag.code.charCodeAt(0),127397+flag.code.charCodeAt(1)):flag.code
        font.pixelSize:22
        color:palette.text
    }
}
