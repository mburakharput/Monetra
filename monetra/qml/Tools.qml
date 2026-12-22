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
        Label { width:parent.width; wrapMode:Text.Wrap; text:"Yalnızca kendi güvenilir yedeğinizi seçin. Mevcut koleksiyonun güvenlik kopyası alınacak, ardından veriler değiştirilecek. Devam edilsin mi?" }
        onAccepted:backend.run("restore",{url:recover.selectedFile.toString()})
    }
    Dialog {
        id:gradeDialog;title:"Kondisyon sıralaması";modal:true;width:500;anchors.centerIn:parent
        onOpened:{noteGrades.text=tools.dataSet.grades.banknote.join(", ");coinGrades.text=tools.dataSet.grades.coin.join(", ")}
        ColumnLayout {
            width:parent.width
            Label {text:"En iyiden en yıpranmışa doğru virgülle ayırın."}
            Label {text:"Banknotlar"}
            TextField {id:noteGrades;Layout.fillWidth:true}
            Label {text:"Madeni paralar"}
            TextField {id:coinGrades;Layout.fillWidth:true}
            Label {text:"Eski kayıtların kondisyonları korunur."}
            Button {text:"Kaydet";onClicked:{backend.run("grades",{banknote:noteGrades.text.split(","),coin:coinGrades.text.split(",")});gradeDialog.close()}}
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
                Flag {code:tools.dataSet.timeline.find(s=>s.country===region.currentText)?.iso2 || tools.dataSet.euroUsers?.[region.currentText] || (region.currentText==="Euro Bölgesi"?"EU":"")}
                Label {text:region.currentText;font.pixelSize:19}
            }
            ComboBox { id:region; visible:tools.page==="Ülkeler"; model:tools.dataSet.atlasCountries;Layout.preferredWidth:300 }
            Button { visible:tools.page==="Ülkeler" && ["Kosova","Karadağ"].includes(region.currentText); text:"Ortak euro banknotları · Avrupa Komisyonu ↗"; onClicked:Qt.openUrlExternally(tools.dataSet.euroSource) }
            Label {
                visible: tools.page==="Ülkeler"
                property var entries: visible ? tools.dataSet.catalog.filter(v=>v.country===region.currentText || (tools.dataSet.euroUsers?.[region.currentText] && v.country==="Euro Bölgesi" && v.kind==="banknote")) : []
                text: entries.filter(v=>v.kind==="banknote").length+" banknot · "+entries.filter(v=>v.kind==="coin").length+" madeni para · "+entries.filter(v=>v.owned>0).length+" çeşit koleksiyonda"
            }
            Repeater {
                model:tools.page==="Ülkeler"?tools.dataSet.periods.filter(p=>p.country===region.currentText):[]
                Button {
                    required property var modelData
                    text:modelData.start+" – "+(modelData.end||"…")+"   "+modelData.currency+" "+(modelData.code||"")+(modelData.subunit?" · "+modelData.subunit:"")+(modelData.successor?"   "+(modelData.factor||"?")+" → 1 "+modelData.successor:"")+"   ↗"
                    onClicked:Qt.openUrlExternally(modelData.source_url)
                }
            }
            Label {visible:tools.page==="Ülkeler";text:"Para birimi dönemleri ve banknotların son geçerlilik günleri farklı olabilir."}
            Repeater {
                model:tools.page==="Ülkeler"?tools.dataSet.timeline.filter(s=>s.country===region.currentText || (tools.dataSet.euroUsers?.[region.currentText] && s.country==="Euro Bölgesi" && s.kind==="banknote")):[]
                Button {text:(modelData.start_year||"—")+"    ·    "+modelData.currency+"    ·    "+modelData.title+"    ·    "+(modelData.issuer||"");onClicked:tools.openSeries(modelData.id)}
            }
            ColumnLayout {
                visible: tools.page==="Akıllı Tanıma"; Layout.fillWidth:true
                Button { text:"Monetra Cep dosyasını içe aktar"; enabled:!tools.dataSet.busy; onClicked:mobileFile.open() }
                Label { text:"Yalnız yeni kayıtlar eklenir. Önceden aktarılan kayıtlar değişmez."; wrapMode:Text.Wrap; Layout.fillWidth:true }
                Label { text:"Yalnızca güvendiğiniz özel Wi-Fi ağında kullanın. Yerel HTTP aktarımı şifrelenmez. QR kod 5 dakika ve tek gönderim için geçerlidir."; wrapMode:Text.Wrap; Layout.fillWidth:true }
                RowLayout {
                    TextField {id:ip;text:tools.dataSet.ip;placeholderText:"Bilgisayarın yerel IPv4 adresi";Layout.preferredWidth:240}
                    Button {text:"QR oluştur";enabled:tools.dataSet.phone_allowed; onClicked:{backend.run("phone",{ip:ip.text});expiry.restart()} }
                    Button {text:"Aktarımı kapat";enabled:!!tools.dataSet.qr;onClicked:backend.run("stop",{})}
                    Timer {id:expiry;interval:300000;onTriggered:backend.run("stop",{})}
                }
                Image { source:tools.dataSet.qr;visible:!!source.toString();Layout.preferredWidth:210;Layout.preferredHeight:210; smooth:false }
                RowLayout {
                    Repeater {
                        model:["front","back"]
                        ColumnLayout {
                            Image { source:modelData==="front"?tools.front:tools.back;Layout.preferredHeight:110; Layout.preferredWidth:225;fillMode:Image.PreserveAspectFit;asynchronous:true;sourceSize.width:400 }
                            Button {text:modelData==="front"?"Ön yüz seç":"Arka yüz seç";onClicked:{tools.face=modelData;choose.open()} }
                        }
                    }
                    Button { text:"Analiz et";enabled:!!tools.front;onClicked:tools.match() }
                    Button { text:"Elle kaydet";onClicked:tools.edit({},tools.front,tools.back) }
                }
                Label {Layout.fillWidth:true;wrapMode:Text.Wrap;text:(tools.dataSet.result.warnings||"")+" "+(tools.dataSet.result.text||"");textFormat:Text.PlainText}
                Label {text:"Yıl adayı · "+(tools.dataSet.result.years||[]).join(" / ");visible:!!tools.dataSet.result.years?.length}
                Label { text:"Eşleşme puanı olasılık değildir. Bir adayı seçip bilgileri ve iki yüzü kontrol edin." }
                Repeater {
                    model:tools.analyzed===tools.front+"|"+tools.back?(tools.dataSet.result.candidates||[]):[]
                    Button {text:modelData.score+"/100   "+modelData.country+" · "+(modelData.kind==="coin"?"Madeni":"Banknot")+" · "+modelData.series+" · "+modelData.title;onClicked:tools.edit({variant_id:modelData.id,kind:modelData.kind,country:modelData.country,currency:modelData.currency,denomination:modelData.denomination},tools.front,tools.back)}
                }
                Label {visible:!!tools.dataSet.result.candidates && !tools.dataSet.result.candidates.length;text:"Aday bulunamadı. Elle kayıt yapabilirsiniz."}
            }
            ColumnLayout {
                visible:tools.page==="Yedekleme ve Ayarlar"
                Button {text:"Kondisyon sınıflarını düzenle";onClicked:gradeDialog.open()}
                Button { text:"Koleksiyon tercihleri";onClicked:tools.setup() }
                Button { text:"Veritabanı ve fotoğrafları yedekle";onClicked:backup.open() }
                Button { text:"Yedekten geri yükle";onClicked:recover.open() }
                Label {text:"Yedekler kişisel bilgiler içerir. Güvenli bir klasör seçin."}
            }
            Repeater {
                model:tools.page==="İstek Listesi"?tools.dataSet.wishes:[]
                RowLayout {
                    Label {Layout.fillWidth:true;wrapMode:Text.Wrap;text:[modelData.name,modelData.series,modelData.title,modelData.priority,modelData.budget?modelData.budget+" TL":"",modelData.notes].join("  ·  ");textFormat:Text.PlainText}
                    Button {text:"Listeden çıkar";onClicked:backend.run("forget",{id:modelData.variant_id})}
                }
            }
            Label {visible:tools.page==="İstek Listesi" && !tools.dataSet.wishes.length;text:"Atlas içinden eksik kupürleri ekleyebilirsiniz."}
        }
    }
}
