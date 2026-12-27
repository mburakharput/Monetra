import QtQuick
import QtQuick.Layouts

Item {
    id: flag
    required property string code
    Layout.preferredWidth: 30
    Layout.preferredHeight: 20
    implicitWidth: 30
    implicitHeight: 20

    property string sourcePath: /^[A-Z]{2}$/.test(flag.code)
        ? "../assets/flags/" + flag.code.toLowerCase() + ".png"
        : ""

    Rectangle {
        anchors.fill: parent
        radius: 3
        color: palette.button
        border.width: 1
        border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.16)
        clip: true

        Image {
            id: img
            anchors.fill: parent
            anchors.margins: 1
            source: flag.sourcePath
            fillMode: Image.PreserveAspectCrop
            smooth: true
            mipmap: true
            asynchronous: false
            visible: status === Image.Ready
        }

        Text {
            anchors.centerIn: parent
            visible: img.status !== Image.Ready
            text: flag.code
            font.pixelSize: 10
            font.bold: true
            color: palette.text
        }
    }
}
