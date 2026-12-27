import QtQuick
import QtQuick.Controls

ComboBox {
    id: control
    property color surface: palette.base
    property color surfaceAlt: palette.button
    property color borderColor: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.16)
    property color accentColor: palette.highlight
    property color textColor: palette.text
    property color mutedColor: palette.placeholderText
    property int popupMaxHeight: 280

    implicitHeight: 38
    leftPadding: 12
    rightPadding: 32
    font.pixelSize: 13

    delegate: ItemDelegate {
        id: rowItem
        width: ListView.view ? ListView.view.width : control.width - 12
        height: 36
        highlighted: control.highlightedIndex === index
        hoverEnabled: true

        contentItem: Label {
            text: control.textRole ? (Array.isArray(control.model) ? modelData[control.textRole] : model[control.textRole]) : modelData
            color: rowItem.highlighted ? "#ffffff" : control.textColor
            font.pixelSize: 13
            font.weight: rowItem.highlighted ? Font.DemiBold : Font.Normal
            elide: Text.ElideRight
            verticalAlignment: Text.AlignVCenter
            leftPadding: 10
            rightPadding: 10
        }

        background: Rectangle {
            radius: 7
            color: rowItem.highlighted
                   ? control.accentColor
                   : (rowItem.hovered ? Qt.rgba(control.accentColor.r, control.accentColor.g, control.accentColor.b, 0.14) : "transparent")
        }
    }

    indicator: Label {
        x: control.width - width - 11
        y: (control.height - height) / 2
        text: "▾"
        font.pixelSize: 13
        color: control.popup.opened ? control.accentColor : control.mutedColor
        rotation: control.popup.opened ? 180 : 0
        Behavior on rotation { NumberAnimation { duration: 120 } }
    }

    contentItem: Label {
        text: control.displayText
        color: control.textColor
        font: control.font
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }

    background: Rectangle {
        implicitWidth: 160
        implicitHeight: 38
        radius: 9
        color: control.hovered ? control.surfaceAlt : control.surface
        border.width: control.activeFocus || control.popup.opened ? 1.5 : 1
        border.color: control.activeFocus || control.popup.opened ? control.accentColor : control.borderColor
        opacity: control.enabled ? 1.0 : 0.45
    }

    popup: Popup {
        y: control.height + 5
        width: Math.max(control.width, 200)
        implicitHeight: Math.min(contentItem.implicitHeight + 12, control.popupMaxHeight)
        padding: 6
        margins: 12

        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: control.popup.visible ? control.delegateModel : null
            currentIndex: control.highlightedIndex
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar {
                policy: ScrollBar.AsNeeded
            }
        }

        background: Rectangle {
            radius: 11
            color: control.surface
            border.width: 1
            border.color: control.borderColor
        }
    }
}
