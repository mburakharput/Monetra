import QtQuick
import QtQuick.Controls

TextField {
    id: field
    implicitHeight: 38
    leftPadding: 12
    rightPadding: 12
    font.pixelSize: 13
    selectByMouse: true
    color: palette.text
    placeholderTextColor: palette.placeholderText
    verticalAlignment: TextInput.AlignVCenter

    background: Rectangle {
        radius: 9
        color: field.enabled ? palette.base : palette.button
        border.width: field.activeFocus ? 1.5 : 1
        border.color: field.activeFocus ? palette.highlight : Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.16)
        opacity: field.enabled ? 1.0 : 0.55
    }
}
