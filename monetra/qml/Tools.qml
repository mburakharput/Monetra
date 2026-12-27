import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import QtQuick.Dialogs as Files

Pane {
    id: tools
    required property string page
    property var dataSet: backend.extra
    property string front: ""
    property string back: ""
    property string face: ""
    signal edit(var record,string frontUrl,string backUrl)
    signal setup()
    signal openSeries(string ident)
    Connections {
        target: backend
        function onPhotosReady() {
            tools.front=backend.extra.front
            tools.back=backend.extra.back
            tools.match()
        }
    }
    property string analyzed: ""
    function match() { analyzed=front+"|"+back;backend.run("recognize",{front:front,back:back}) }
    Files.FileDialog {
        id: mobileFile
        title: "Monetra Cep kayıtlarını ekle"
        nameFilters: ["Monetra Cep (*.json)"]
        onAccepted: backend.run("mobile",{url:selectedFile.toString()})
    }
    Files.FileDialog { id: choose; nameFilters:["Fotoğraf (*.jpg *.jpeg *.png *.webp)"]; onAccepted: { if(tools.face==="front") tools.front=selectedFile.toString(); else tools.back=selectedFile.toString() } }
    Files.FileDialog { id: backup; fileMode: Files.FileDialog.SaveFile; defaultSuffix:"zip"; nameFilters:["Monetra (*.zip)"]; onAccepted: backend.run("backup",{url:selectedFile.toString()}) }
    Files.FileDialog { id: recover; nameFilters:["Monetra (*.zip)"]; onAccepted: confirm.open() }
    Dialog {
        id: confirm; modal:true; anchors.centerIn: parent; width:450
        title:"Arşivi geri yükle"; standardButtons:Dialog.Yes|Dialog.No
        Component.onCompleted: { const y = standardButton(Dialog.Yes); if (y) y.text = "Evet"; const n = standardButton(Dialog.No); if (n) n.text = "Hayır" }
        Label { width:parent.width; wrapMode:Text.Wrap; text:"Yalnızca kendi güvenilir yedeğinizi seçin. Mevcut koleksiyonun güvenlik kopyası alınacak, ardından veriler değiştirilecek. Devam edilsin mi?" }
        onAccepted:backend.run("restore",{url:recover.selectedFile.toString()})
    }
    component ModernBtn: Button {
        id: mb
        property bool primary: false
        font.pixelSize: 13
        implicitHeight: 38
        leftPadding: 16; rightPadding: 16
        contentItem: Label {
            text: mb.text
            font.pixelSize: mb.font.pixelSize
            font.weight: mb.primary ? Font.DemiBold : Font.Normal
            color: mb.primary ? "#ffffff" : palette.text
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 9
            color: mb.primary
                   ? (mb.down ? Qt.darker(palette.highlight, 1.15) : palette.highlight)
                   : (mb.down ? Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14) : palette.button)
            border.width: mb.primary ? 0 : 1
            border.color: mb.hovered ? palette.highlight : Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.16)
            opacity: mb.enabled ? 1.0 : 0.45
        }
    }
    Dialog {
        id:gradeDialog;title:"Kondisyon sıralaması";modal:true;width:500;anchors.centerIn:parent
        onOpened:{noteGrades.text=tools.dataSet.grades.banknote.join(", ");coinGrades.text=tools.dataSet.grades.coin.join(", ")}
        ColumnLayout {
            width:parent.width
            Label {text:"En iyiden en yıpranmışa doğru virgülle ayırın."}
            Label {text:"Banknotlar"}
            ModernField {id:noteGrades;Layout.fillWidth:true}
            Label {text:"Madeni paralar"}
            ModernField {id:coinGrades;Layout.fillWidth:true}
            Label {text:"Eski kayıtların kondisyonları korunur."}
            ModernBtn {text:"Kaydet";primary:true;onClicked:{backend.run("grades",{banknote:noteGrades.text.split(","),coin:coinGrades.text.split(",")});gradeDialog.close()}}
        }
    }
    ScrollView {
        anchors.fill:parent
        contentWidth:availableWidth
        ColumnLayout {
            width:parent.width; spacing:12
            Label { text:tools.page; font.pixelSize:23; font.bold:true }
            RowLayout {
                visible:tools.page==="Ülkeler"
                spacing: 10
                Flag {code:tools.dataSet.timeline.find(s=>s.country===region.currentText)?.iso2 || tools.dataSet.euroUsers?.[region.currentText] || (region.currentText==="Euro Bölgesi"?"EU":"")}
                Label {text:region.currentText;font.pixelSize:20;font.bold:true}
            }
            ModernCombo { id:region; visible:tools.page==="Ülkeler"; model:tools.dataSet.atlasCountries; Layout.preferredWidth:320; popupMaxHeight:320 }
            ModernBtn { visible:tools.page==="Ülkeler" && ["Kosova","Karadağ"].includes(region.currentText); text:"Ortak euro banknotları · Avrupa Komisyonu ↗"; onClicked:Qt.openUrlExternally(tools.dataSet.euroSource) }
            Label {
                visible: tools.page==="Ülkeler"
                property var entries: visible ? tools.dataSet.catalog.filter(v=>v.country===region.currentText || (tools.dataSet.euroUsers?.[region.currentText] && v.country==="Euro Bölgesi" && v.kind==="banknote")) : []
                text: entries.filter(v=>v.kind==="banknote").length+" banknot · "+entries.filter(v=>v.kind==="coin").length+" madeni para · "+entries.filter(v=>v.owned>0).length+" çeşit koleksiyonda"
                opacity: 0.78
            }
            Repeater {
                model:tools.page==="Ülkeler"?tools.dataSet.periods.filter(p=>p.country===region.currentText):[]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true; Layout.preferredHeight: 42; radius: 9
                    color: periodArea.containsMouse ? palette.highlight : palette.button
                    border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    RowLayout {
                        anchors.fill: parent; anchors.leftMargin: 14; anchors.rightMargin: 14; spacing: 10
                        Label {
                            text: modelData.start+" – "+(modelData.end||"…")+"   "+modelData.currency+" "+(modelData.code||"")+(modelData.subunit?" · "+modelData.subunit:"")+(modelData.successor?"   "+(modelData.factor||"?")+" → 1 "+modelData.successor:"")
                            color: periodArea.containsMouse ? "#ffffff" : palette.text
                            Layout.fillWidth: true; elide: Text.ElideRight
                        }
                        Label { text: "↗"; color: periodArea.containsMouse ? "#ffffff" : palette.placeholderText }
                    }
                    MouseArea { id: periodArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: Qt.openUrlExternally(modelData.source_url) }
                }
            }
            Label {visible:tools.page==="Ülkeler";text:"Para birimi dönemleri ve banknotların son geçerlilik günleri farklı olabilir.";opacity:0.7;font.pixelSize:12}
            Repeater {
                model:tools.page==="Ülkeler"?tools.dataSet.timeline.filter(s=>s.country===region.currentText || (tools.dataSet.euroUsers?.[region.currentText] && s.country==="Euro Bölgesi" && s.kind==="banknote")):[]
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true; Layout.preferredHeight: 62; radius: 10
                    color: seriesArea.containsMouse ? palette.highlight : palette.base
                    border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    RowLayout {
                        anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 14; spacing: 12
                        Rectangle {
                            Layout.preferredWidth: 34; Layout.preferredHeight: 34; radius: 8
                            color: seriesArea.containsMouse ? Qt.rgba(1, 1, 1, 0.18) : palette.button
                            Label {
                                anchors.centerIn: parent
                                text: modelData.kind==="coin" ? "◉" : "▱"
                                color: seriesArea.containsMouse ? "#ffffff" : palette.highlight
                                font.pixelSize: 16
                            }
                        }
                        ColumnLayout {
                            Layout.fillWidth: true; spacing: 2
                            Label {
                                text: modelData.title
                                font.pixelSize: 14; font.bold: true
                                color: seriesArea.containsMouse ? "#ffffff" : palette.text
                                Layout.fillWidth: true; elide: Text.ElideRight
                            }
                            Label {
                                text: [modelData.kind==="coin" ? "Madeni para" : "Banknot", modelData.currency, modelData.issuer].filter(Boolean).join("  ·  ")
                                font.pixelSize: 12
                                color: seriesArea.containsMouse ? "#e7edff" : palette.placeholderText
                                Layout.fillWidth: true; elide: Text.ElideRight
                            }
                        }
                        Rectangle {
                            visible: !!modelData.start_year
                            radius: 6; height: 24; width: yearLbl.implicitWidth + 14
                            color: seriesArea.containsMouse ? Qt.rgba(1, 1, 1, 0.18) : palette.button
                            Label {
                                id: yearLbl; anchors.centerIn: parent
                                text: modelData.end_year ? modelData.start_year + "–" + modelData.end_year : String(modelData.start_year)
                                font.pixelSize: 11; font.bold: true
                                color: seriesArea.containsMouse ? "#ffffff" : palette.text
                            }
                        }
                        Label { text: "→"; font.pixelSize: 15; color: seriesArea.containsMouse ? "#ffffff" : palette.placeholderText }
                    }
                    MouseArea { id: seriesArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: tools.openSeries(modelData.id) }
                }
            }
            ColumnLayout {
                visible: tools.page === "Akıllı Tanıma"; Layout.fillWidth: true; spacing: 14
                Rectangle {
                    Layout.fillWidth: true; implicitHeight: phoneCard.implicitHeight + 28; radius: 12
                    color: palette.base; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    ColumnLayout {
                        id: phoneCard
                        anchors.fill: parent; anchors.margins: 14; spacing: 10
                        RowLayout {
                            Layout.fillWidth: true; spacing: 10
                            Label { text: "Telefon ve Monetra Cep Aktarımı"; font.pixelSize: 15; font.bold: true; Layout.fillWidth: true }
                            ModernBtn { text: "Monetra Cep dosyasını içe aktar"; enabled: !tools.dataSet.busy; onClicked: mobileFile.open() }
                        }
                        Label {
                            text: "Yalnız yeni kayıtlar eklenir. Yerel HTTP aktarımı şifrelenmez; yalnızca güvendiğiniz özel Wi-Fi ağında kullanın. QR kod 5 dakika ve tek gönderim için geçerlidir."
                            wrapMode: Text.Wrap; Layout.fillWidth: true; opacity: 0.72; font.pixelSize: 12
                        }
                        RowLayout {
                            spacing: 10
                            ModernField { id: ip; text: tools.dataSet.ip; placeholderText: "Bilgisayarın yerel IPv4 adresi"; Layout.preferredWidth: 240 }
                            ModernBtn { text: "QR oluştur"; primary: true; enabled: tools.dataSet.phone_allowed; onClicked: { backend.run("phone", { ip: ip.text }); expiry.restart() } }
                            ModernBtn { text: "Aktarımı kapat"; enabled: !!tools.dataSet.qr; onClicked: backend.run("stop", {}) }
                            Timer { id: expiry; interval: 300000; onTriggered: backend.run("stop", {}) }
                        }
                        Rectangle {
                            visible: !!tools.dataSet.qr
                            Layout.preferredWidth: 224; Layout.preferredHeight: 224; radius: 10
                            color: "#ffffff"; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.16)
                            Image { anchors.centerIn: parent; source: tools.dataSet.qr; width: 204; height: 204; smooth: false }
                        }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; implicitHeight: scanCard.implicitHeight + 28; radius: 12
                    color: palette.base; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    ColumnLayout {
                        id: scanCard
                        anchors.fill: parent; anchors.margins: 14; spacing: 12
                        Label { text: "Fotoğraftan Akıllı Tanıma"; font.pixelSize: 15; font.bold: true }
                        RowLayout {
                            Layout.fillWidth: true; spacing: 14
                            Repeater {
                                model: ["front", "back"]
                                ColumnLayout {
                                    Layout.fillWidth: true; spacing: 8
                                    Rectangle {
                                        Layout.fillWidth: true; Layout.preferredHeight: 150; radius: 10
                                        color: palette.button; border.width: 1
                                        border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.18)
                                        clip: true
                                        Image {
                                            id: scanImg
                                            anchors.fill: parent; anchors.margins: 6
                                            source: modelData === "front" ? tools.front : tools.back
                                            fillMode: Image.PreserveAspectFit; asynchronous: true; sourceSize.width: 480
                                        }
                                        Label {
                                            anchors.centerIn: parent
                                            visible: !scanImg.source.toString().length
                                            text: modelData === "front" ? "Ön yüz fotoğrafı seçin" : "Arka yüz fotoğrafı (isteğe bağlı)"
                                            opacity: 0.6; font.pixelSize: 13
                                        }
                                    }
                                    ModernBtn {
                                        Layout.fillWidth: true
                                        text: modelData === "front" ? "Ön yüz seç" : "Arka yüz seç"
                                        onClicked: { tools.face = modelData; choose.open() }
                                    }
                                }
                            }
                        }
                        RowLayout {
                            spacing: 10
                            ModernBtn { text: "Analiz et"; primary: true; enabled: !!tools.front; onClicked: tools.match() }
                            ModernBtn { text: "Elle kaydet"; onClicked: tools.edit({}, tools.front, tools.back) }
                            Item { Layout.fillWidth: true }
                        }
                    }
                }
                Rectangle {
                    Layout.fillWidth: true; implicitHeight: resultCard.implicitHeight + 28; radius: 12
                    color: palette.base; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    ColumnLayout {
                        id: resultCard
                        anchors.fill: parent; anchors.margins: 14; spacing: 8
                        Label {
                            visible: !!tools.dataSet.result.warnings || !!tools.dataSet.result.text
                            Layout.fillWidth: true; wrapMode: Text.Wrap
                            text: (tools.dataSet.result.warnings || "") + " " + (tools.dataSet.result.text || "")
                            textFormat: Text.PlainText; font.pixelSize: 13
                        }
                        Label {
                            text: "Yıl adayı · " + (tools.dataSet.result.years || []).join(" / ")
                            visible: !!tools.dataSet.result.years?.length; opacity: 0.85; font.pixelSize: 12
                        }
                        Label {
                            text: "Eşleşme puanı olasılık değildir. Bir adayı seçip bilgileri ve iki yüzü kontrol edin."
                            opacity: 0.68; font.pixelSize: 12; wrapMode: Text.Wrap; Layout.fillWidth: true
                        }
                        Repeater {
                            model: tools.analyzed === tools.front + "|" + tools.back ? (tools.dataSet.result.candidates || []) : []
                            delegate: Rectangle {
                                required property var modelData
                                Layout.fillWidth: true; Layout.preferredHeight: 48; radius: 9
                                color: candArea.containsMouse ? palette.highlight : palette.button
                                border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                                RowLayout {
                                    anchors.fill: parent; anchors.leftMargin: 12; anchors.rightMargin: 12; spacing: 10
                                    Rectangle {
                                        radius: 6; height: 24; width: scoreLbl.implicitWidth + 14
                                        color: candArea.containsMouse ? Qt.rgba(1, 1, 1, 0.22) : palette.highlight
                                        Label { id: scoreLbl; anchors.centerIn: parent; text: modelData.score + "/100"; color: "#ffffff"; font.pixelSize: 11; font.bold: true }
                                    }
                                    Label {
                                        text: modelData.country + " · " + (modelData.kind === "coin" ? "Madeni" : "Banknot") + " · " + modelData.series + " · " + modelData.title
                                        color: candArea.containsMouse ? "#ffffff" : palette.text
                                        Layout.fillWidth: true; elide: Text.ElideRight; font.pixelSize: 13
                                    }
                                    Label { text: "→"; color: candArea.containsMouse ? "#ffffff" : palette.placeholderText }
                                }
                                MouseArea {
                                    id: candArea; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onClicked: tools.edit({ variant_id: modelData.id, kind: modelData.kind, country: modelData.country, currency: modelData.currency, denomination: modelData.denomination }, tools.front, tools.back)
                                }
                            }
                        }
                        Label {
                            visible: !!tools.dataSet.result.candidates && !tools.dataSet.result.candidates.length
                            text: "Aday bulunamadı. Elle kayıt yapabilirsiniz."; opacity: 0.7
                        }
                    }
                }
            }
            Rectangle {
                visible: tools.page === "Yedekleme ve Ayarlar"
                Layout.preferredWidth: 460; implicitHeight: settingsCard.implicitHeight + 28; radius: 12
                color: palette.base; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                ColumnLayout {
                    id: settingsCard
                    anchors.fill: parent; anchors.margins: 14; spacing: 10
                    ModernBtn { Layout.fillWidth: true; text: "Kondisyon sınıflarını düzenle"; onClicked: gradeDialog.open() }
                    ModernBtn { Layout.fillWidth: true; text: "Koleksiyon tercihleri"; onClicked: tools.setup() }
                    ModernBtn { Layout.fillWidth: true; primary: true; text: "Veritabanı ve fotoğrafları yedekle"; onClicked: backup.open() }
                    ModernBtn { Layout.fillWidth: true; text: "Yedekten geri yükle"; onClicked: recover.open() }
                    Label { text: "Yedekler kişisel bilgiler içerir. Güvenli bir klasör seçin."; opacity: 0.7; font.pixelSize: 12; wrapMode: Text.Wrap; Layout.fillWidth: true }
                }
            }
            Repeater {
                model: tools.page === "İstek Listesi" ? tools.dataSet.wishes : []
                delegate: Rectangle {
                    required property var modelData
                    Layout.fillWidth: true; implicitHeight: wishRow.implicitHeight + 20; radius: 10
                    color: palette.base; border.width: 1; border.color: Qt.rgba(palette.text.r, palette.text.g, palette.text.b, 0.14)
                    RowLayout {
                        id: wishRow
                        anchors.fill: parent; anchors.margins: 10; spacing: 10
                        Label {
                            Layout.fillWidth: true; wrapMode: Text.Wrap
                            text: [modelData.name, modelData.series, modelData.title, modelData.priority, modelData.budget ? modelData.budget + " TL" : "", modelData.notes].filter(Boolean).join("  ·  ")
                            textFormat: Text.PlainText
                        }
                        ModernBtn { text: "Listeden çıkar"; onClicked: backend.run("forget", { id: modelData.variant_id }) }
                    }
                }
            }
            Label { visible: tools.page === "İstek Listesi" && !tools.dataSet.wishes.length; text: "Atlas içinden eksik kupürleri ekleyebilirsiniz."; opacity: 0.7 }
        }
    }
}
