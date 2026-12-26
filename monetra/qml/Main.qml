import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs as Files

ApplicationWindow {
    id: root
    width: 1536
    height: 980
    minimumWidth: 1100
    minimumHeight: 720
    visible: true
    title: backend.extra.name+" | Dünya Paraları Atlası"
    Component.onCompleted: if(!backend.extra.setup) prefs.open()
    onClosing: function(close) { if(backend.extra.busy) close.accepted=false; else backend.run("stop",{}) }
    color: canvas
    property color canvas: backend.dark ? "#10141f" : "#edf1f7"
    property color sidebar: backend.dark ? "#151b29" : "#f7f9fc"
    property color panel: backend.dark ? "#1a202e" : "#ffffff"
    property color inner: backend.dark ? "#202737" : "#eef2f8"
    property color stroke: backend.dark ? "#303849" : "#d5deeb"
    property color ink: backend.dark ? "#f4f6fc" : "#182435"
    property color muted: backend.dark ? "#a1aec3" : "#627187"
    property color blue: "#2863cf"
    property color green: backend.dark ? "#60cb96" : "#087c52"
    property color gold: "#e6ad5c"
    property string currentPage: "Genel Bakış"
    property string kind: "all"
    property var item: backend.selected
    property var linked: backend.linkedSeries
    property var series: backend.selectedSeries
    property string notice: ""
    property bool isCollection: ["Genel Bakış","Tüm Koleksiyon","Banknotlar","Madeni Paralar"].indexOf(currentPage)>=0
    property bool isAtlas: currentPage === "Dünya Paraları Atlası"
    palette.placeholderText: muted
    palette.window: canvas
    palette.windowText: ink
    palette.base: panel
    palette.text: ink
    palette.button: inner
    palette.buttonText: ink
    palette.highlight: blue
    palette.highlightedText: "#ffffff"

    function applyFilters() {
        const sorts = ["new","country","denomination","year","condition","value"]
        backend.filter(search.text,kind,sortBox.currentIndex < 0 ? "new" : sorts[sortBox.currentIndex])
    }
    function navigate(page) {
        if (root.isCollection && ["Genel Bakış","Tüm Koleksiyon","Banknotlar","Madeni Paralar"].indexOf(page)<0) advanced.clearFilters()
        currentPage=page
        kind=page==="Banknotlar"?"banknote":page==="Madeni Paralar"?"coin":"all"
        search.text=""
        detailTabs.currentIndex=0
        applyFilters()
    }
    function targetText(s) {
        return s.goals ? s.completed+"/"+s.goals+" kupür · %"+s.percent+" · "+s.missing+" eksik" : "Takipte kupür yok"
    }
    function displayValue() {
        if (backend.stats.value === null || backend.stats.value === undefined) return "—"
        return Number(backend.stats.value).toLocaleString(Qt.locale("tr_TR"),"f",2)+" "+backend.stats.base
    }
    function openEditor(record) {
        editor.record=record || ({})
        countryField.text=record.country || ""
        currencyField.text=record.currency || ""
        denominationField.text=record.denomination || ""
        typeField.currentIndex=record.kind==="coin"?1:0
        yearField.text=record.year ? String(record.year) : ""
        quantityField.value=record.quantity || 1
        conditionField.currentIndex=Math.max(0,conditionField.model.indexOf(record.condition || "Belirtilmedi"))
        notesField.text=record.notes || ""
        serial.text=record.serial||""
        mint.text=record.mint||""
        method.text=record.method||""
        acquired.text=record.acquired||""
        editor.more=[];editor.removed=[]
        editor.front=""
        editor.back=""
        editor.open()
    }
    Connections {
        target: backend
        function onSaved(){editor.close();advanced.reset();root.navigate("Tüm Koleksiyon")}
        function onMessage(text) { root.notice=text; noticeTimer.restart() }
    }
    Timer { id: noticeTimer; interval: 8000; onTriggered: root.notice="" }

    component BodyText: Label { textFormat:Text.PlainText; color: root.ink; font.pixelSize: 14; elide: Text.ElideRight }
    component MutedText: Label { textFormat:Text.PlainText; color: root.muted; font.pixelSize: 12; wrapMode: Text.WordWrap }
    component Heading: Label { textFormat:Text.PlainText; color: root.ink; font.pixelSize: 18; font.bold: true; elide: Text.ElideRight }
    component Card: Rectangle { color: root.panel; radius: 13; border.color: root.stroke; border.width: 1 }
    component Action: Button {
        id: action
        property bool primary: false
        font.pixelSize: 13
        padding: 11
        contentItem: Label {
            text: action.text; color: action.primary?"#ffffff":root.ink
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
            font: action.font; elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 8
            color: action.primary ? (action.down?"#194aab":root.blue) : (action.down?root.stroke:root.inner)
            border.color: action.hovered ? root.blue : "transparent"
            opacity: action.enabled?1:0.45
        }
    }
    component Stat: Card {
        property string symbol
        property string value
        property string caption
        property color accent: root.blue
        Layout.fillWidth: true
        Layout.preferredHeight: 86
        RowLayout {
            anchors.fill: parent; anchors.margins: 14; spacing: 12
            Rectangle {
                Layout.preferredWidth: 48; Layout.preferredHeight: 48; radius: 12
                color: Qt.rgba(accent.r,accent.g,accent.b,0.15)
                Label { anchors.centerIn: parent; text: symbol; font.pixelSize: 25; color: accent }
            }
            ColumnLayout {
                Layout.fillWidth: true; spacing: 4
                Label { text: value; color: root.ink; font.pixelSize: 21; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
                MutedText { text: caption; Layout.fillWidth: true }
            }
        }
    }
    component PhotoPanel: Rectangle {
        id: face
        property string caption
        property string imageUrl
        property string originalUrl
        color: root.inner; radius: 8
        border.color: root.stroke
        Layout.fillWidth: true; Layout.fillHeight: true
        Image {
            anchors.fill: parent; anchors.margins: 8
            source: face.imageUrl
            fillMode: Image.PreserveAspectFit; asynchronous: true
            visible: source.toString().length>0
        }
        Column {
            anchors.centerIn: parent
            visible: face.imageUrl.length===0
            spacing: 6
            Label { anchors.horizontalCenter: parent.horizontalCenter; text: "▧"; color: root.muted; font.pixelSize: 34 }
            MutedText { text: face.caption+" yüklenmedi" }
        }
        Rectangle {
            anchors.left: parent.left; anchors.bottom: parent.bottom; anchors.margins: 8
            radius: 5; color: root.panel; width: faceLabel.implicitWidth+16; height: 24
            MutedText { id: faceLabel; anchors.centerIn: parent; text: face.caption }
        }
        TapHandler { enabled: face.imageUrl.length>0; onTapped: { enlarged.source=face.originalUrl || face.imageUrl; zoom.open() } }
    }

    RowLayout {
        enabled: !backend.extra.busy; anchors.fill: parent; spacing: 0
        Rectangle {
            Layout.preferredWidth: 256; Layout.fillHeight: true; color: root.sidebar
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 14; spacing: 9
                RowLayout {
                    Layout.fillWidth: true; Layout.preferredHeight: 70; spacing: 10
                    Image {
                        Layout.preferredWidth: 60; Layout.preferredHeight: 60
                        source: "../assets/monetra-192.png"; mipmap: true; fillMode: Image.PreserveAspectFit
                    }
                    ColumnLayout {
                        Layout.fillWidth: true; spacing: 4
                        Heading { text: "Monetra"; font.pixelSize: 23 }
                        MutedText { text: "Dünya Paraları Atlası"; Layout.fillWidth: true }
                    }
                }
                Rectangle { Layout.fillWidth: true; height: 1; color: root.stroke }
                Repeater {
                    model: [
                        ["⌂","Genel Bakış"],["▤","Tüm Koleksiyon"],["▱","Banknotlar"],["◉","Madeni Paralar"],
                        ["◎","Ülkeler"],["◈","Dünya Paraları Atlası"],["▧","Akıllı Tanıma"],
                        ["☆","İstek Listesi"],["↗","Değer Analizi"],["▥","İstatistikler"],["⚙","Yedekleme ve Ayarlar"]
                    ]
                    delegate: Button {
                        id: nav
                        required property var modelData
                        Layout.fillWidth: true; Layout.preferredHeight: Math.min(48,(root.height-305)/11)
                        onClicked: root.navigate(modelData[1])
                        background: Rectangle {
                            radius: 10
                            color: root.currentPage===nav.modelData[1]?root.blue:nav.hovered?root.inner:"transparent"
                        }
                        contentItem: RowLayout {
                            spacing: 12
                            Label { color: root.currentPage===nav.modelData[1]?"#ffffff":root.muted; text: nav.modelData[0]; font.pixelSize: 25; Layout.preferredWidth: 34; horizontalAlignment: Text.AlignHCenter }
                            Label { color: root.currentPage===nav.modelData[1]?"#ffffff":root.ink; text: nav.modelData[1]; font.pixelSize: 14; Layout.fillWidth: true; elide: Text.ElideRight }
                        }
                    }
                }
                Item { Layout.fillHeight: true }
                Rectangle { Layout.fillWidth: true; height: 1; color: root.stroke }
                RowLayout {
                    Layout.fillWidth: true
                    BodyText { text: backend.dark?"Koyu tema":"Açık tema"; Layout.fillWidth: true }
                    Switch { checked: backend.dark; onToggled: backend.setDark(checked) }
                }
                MutedText { text: "v0.15.0 · Geliştirme sürümü"; Layout.fillWidth: true }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.margins: 17; spacing: 13
            RowLayout {
                Layout.fillWidth: true; spacing: 11
                TextField {
                    id: search; visible:root.isCollection||root.isAtlas||root.currentPage==="Değer Analizi"
                    Layout.fillWidth: true; Layout.preferredHeight: 45
                    placeholderText: root.isAtlas?"Atlas içinde ülke, birim veya seri ara...":"Para ara (ülke, birim, değer, yıl...)"
                    color: root.ink; placeholderTextColor: root.muted; selectByMouse: true
                    onTextChanged: debounce.restart()
                    background: Rectangle { radius: 12; color: root.panel; border.color: search.activeFocus?root.blue:root.stroke }
                }
                Timer { id: debounce; interval: 180; onTriggered: root.applyFilters() }
                ComboBox {
                    id: sortBox
                    Layout.preferredWidth: 158; model: ["Son eklenen","Ülke","Nominal değer","Basım yılı","Kondisyon","Piyasa değeri"]
                    onActivated: root.applyFilters()
                    visible: root.isCollection
                }
                Action { text:advanced.hasFilters?"Filtreler •":"Filtreler";visible:root.isCollection;onClicked:advanced.open() }
                Action { text:"Rapor"; visible:root.isCollection; onClicked:exportFile.open() }
                Action { text: "＋ Para ekle"; primary: true; onClicked: root.openEditor({}) }
            }
            RowLayout {
                Layout.fillWidth: true; spacing: 10
                Stat { symbol: "◎"; value: String(backend.stats.countries || 0); caption: "Ülke"; accent: "#6aa5ff" }
                Stat { symbol: "▱"; value: String(backend.stats.banknotes || 0); caption: "Banknot"; accent: root.green }
                Stat { symbol: "◉"; value: String(backend.stats.coins || 0); caption: "Madeni para"; accent: root.gold }
                Stat { symbol: "★"; value: String(backend.stats.total || 0); caption: "Toplam parça"; accent: root.gold }
                Stat { symbol: "◇"; value: root.displayValue(); caption: backend.stats.valued===backend.stats.total && backend.stats.total>0?"Tahmini değer":"Tahmini değer · kısmi"; accent: root.green }
            }
            StackLayout {
                Layout.fillWidth: true; Layout.fillHeight: true
                currentIndex: root.isCollection?0:root.isAtlas?1:root.currentPage==="Değer Analizi"?2:root.currentPage==="İstatistikler"?3:4

                // Collection and dashboard share the same approved layout.
                ColumnLayout {
                    spacing: 12
                    RowLayout {
                        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 11
                        Card {
                            Layout.preferredWidth: Math.max(275,(root.width-256)*0.25); Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12; spacing: 10
                                Heading { text: "Koleksiyonunuz"; Layout.fillWidth: true }
                                RowLayout {
                                    Layout.fillWidth: true; spacing: 3
                                    Action { text: "Tümü"; Layout.fillWidth: true; primary: root.kind==="all"; onClicked: {root.kind="all";root.applyFilters()} }
                                    Action { text: "Banknot"; Layout.fillWidth: true; primary: root.kind==="banknote"; onClicked: {root.kind="banknote";root.applyFilters()} }
                                    Action { text: "Madeni"; Layout.fillWidth: true; primary: root.kind==="coin"; onClicked: {root.kind="coin";root.applyFilters()} }
                                }
                                GridView {
                                    id: grid
                                    Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                                    model: backend.items
                                    cellWidth: width/2; cellHeight: 145
                                    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                                    delegate: Item {
                                        id: tile
                                        required property var modelData
                                        width: grid.cellWidth; height: grid.cellHeight
                                        Rectangle {
                                            anchors.fill: parent; anchors.margins: 4; radius: 9
                                            color: root.inner; border.width: root.item.id===tile.modelData.id?2:1
                                            border.color: root.item.id===tile.modelData.id?root.blue:root.stroke
                                            ColumnLayout {
                                                anchors.fill: parent; anchors.margins: 8; spacing: 4
                                                Image { Layout.fillWidth: true; Layout.fillHeight: true; source: tile.modelData.front_url; fillMode: Image.PreserveAspectFit; asynchronous: true; visible: tile.modelData.front_url!=="" }
                                                Label { visible: tile.modelData.front_url===""; text: tile.modelData.kind==="coin"?"◉":"▱"; font.pixelSize: 40; color: root.muted; Layout.alignment: Qt.AlignHCenter; Layout.fillHeight: true; verticalAlignment: Text.AlignVCenter }
                                                BodyText { text: tile.modelData.country; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter }
                                                MutedText { text: tile.modelData.denomination+" "+tile.modelData.currency+" · "+tile.modelData.quantity+" adet"; Layout.fillWidth: true; horizontalAlignment: Text.AlignHCenter }
                                            }
                                            TapHandler { onTapped: { backend.select(tile.modelData.id); detailTabs.currentIndex=0 } }
                                        }
                                    }
                                    Label { anchors.centerIn: parent; visible: grid.count===0; text: search.text?"Eşleşen kayıt yok.":"Henüz para eklenmedi."; color: root.muted; font.pixelSize: 14 }
                                }
                                Action { text: "＋ Fotoğraf / para ekle"; Layout.fillWidth: true; primary: true; onClicked: root.openEditor({}) }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.fillHeight: true
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 15; spacing: 12
                                RowLayout {
                                    Layout.fillWidth: true
                                    Flag { code:root.linked.iso2 || (root.linked.country==="Euro Bölgesi"?"EU":"");visible:!!code }
                                    Heading { text: root.item.id ? root.item.country+" – "+root.item.currency : "Koleksiyon detayları"; Layout.fillWidth: true; font.pixelSize: 24 }
                                    Rectangle {
                                        property string status:root.linked.selected_variant?.status||""
                                        visible:!!status && root.width>1280
                                        Layout.preferredWidth:badge.implicitWidth+20;Layout.preferredHeight:30;radius:15
                                        color:status.startsWith("Tedavülde (")||status==="Tedavülde"?"#18543e":"#604622"
                                        Label {id:badge;anchors.centerIn:parent;color:"white";text:parent.status;font.pixelSize:12}
                                    }
                                    Action { text: "Düzenle"; visible: !!root.item.id; onClicked: root.openEditor(root.item) }
                                    Action { text: "Sil"; visible: !!root.item.id; onClicked: deleteDialog.open() }
                                }
                                RowLayout {
                                    Layout.fillWidth: true; Layout.fillHeight: true; Layout.minimumHeight: 155; spacing: 12
                                    PhotoPanel { caption: "Ön yüz"; imageUrl: root.item.front_url || ""; originalUrl: root.item.front_original || "" }
                                    PhotoPanel { caption: "Arka yüz"; imageUrl: root.item.back_url || ""; originalUrl: root.item.back_original || "" }
                                }
                                TabBar {
                                    id: detailTabs
                                    Layout.fillWidth: true
                                    TabButton { text: "Genel Bilgiler" }
                                    TabButton { text: "Seri Bilgileri" }
                                    TabButton { text: "Koleksiyon Durumu" }
                                    TabButton { text: "Notlar" }
                                }
                                Rectangle {
                                    color: root.inner; radius: 9; Layout.fillWidth: true; Layout.preferredHeight: 148
                                    StackLayout {
                                        anchors.fill: parent; anchors.margins: 12; currentIndex: detailTabs.currentIndex
                                        RowLayout {
                                            ColumnLayout {
                                                Layout.fillWidth: true
                                                BodyText { text: "Para birimi: "+(root.item.currency || "—")+" "+(root.linked.code||"")+" "+(root.linked.symbol||"") }
                                                BodyText { text: "Nominal değer: "+(root.item.denomination || "—") }
                                                BodyText { text: "Tür: "+(root.item.kind_label || "—") }
                                                BodyText { text: "Basım yılı: "+(root.item.year || "—") }
                                            }
                                            ColumnLayout {
                                                Layout.fillWidth: true
                                                BodyText { text: "Emisyon: "+(root.linked.title || "Katalog eşleşmesi yok"); Layout.fillWidth: true }
                                                BodyText { text: "Tedavül: "+(root.linked.selected_variant ? root.linked.selected_variant.status : "Doğrulanmadı"); Layout.fillWidth: true }
                                                BodyText { text: "Kondisyon: "+(root.item.condition || "—") }
                                                BodyText {text:root.linked.selected_variant?.title||"";Layout.fillWidth:true;visible:!!root.linked.id}
                                            }
                                        }
                                        ColumnLayout {
                                            Heading { text: root.linked.title ? root.linked.title+" · "+root.linked.selected_variant.title:"Katalog serisi bağlanmadı";Layout.fillWidth:true }
                                            Action {visible:!!root.item.id;text:"Seri bağlantısını düzenle";onClicked:linkDialog.open()}
                                            MutedText { text: root.linked.id ? root.linked.line+" · "+root.linked.position+". kupür · "+root.linked.issuer+" · "+root.linked.variants.filter(v=>v.owned>0).length+"/"+root.linked.variants.length+" varyant" : "Atlas içindeki uygun katalog varyantından koleksiyon kaydı oluşturabilirsiniz."; Layout.fillWidth: true }
                                        }
                                        ColumnLayout {
                                            ListView {
                                                Layout.fillWidth:true;Layout.preferredHeight:54;visible:count>0
                                                model:backend.gallery;orientation:ListView.Horizontal;clip:true;spacing:8
                                                delegate:Image {required property var modelData;source:modelData.thumb;width:80;height:52;fillMode:Image.PreserveAspectFit;asynchronous:true
                                                    TapHandler {onTapped:{enlarged.source=modelData.url;zoom.open()}}}
                                            }
                                            BodyText { text: "Sahip olunan adet: "+(root.item.quantity || 0) }
                                            MutedText { text: "Katalog eşleşmesi, aynı kupürün farklı tasarımlarını ayırt eder."; Layout.fillWidth: true }
                                        }
                                        ScrollView {
                                            Layout.fillWidth: true; Layout.fillHeight: true
                                            TextArea { readOnly: true; text: root.item.notes || "Not eklenmedi."; color: root.ink; wrapMode: TextEdit.Wrap }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    RowLayout {
                        Layout.fillWidth: true; spacing: 10
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "Seri Tamamlama Durumu"; Layout.fillWidth: true }
                                ListView {
                                    Layout.fillWidth:true; Layout.preferredHeight:46; clip:true
                                    orientation:ListView.Horizontal; spacing:4
                                    model:root.linked.variants||[]
                                    delegate: Rectangle {
                                        required property var modelData
                                        width:53;height:44;radius:5;color:root.inner
                                        border.color:modelData.id===root.item.variant_id?root.blue:(modelData.owned?root.green:root.stroke)
                                        border.width:modelData.id===root.item.variant_id?2:1
                                        opacity:modelData.excluded?0.48:1
                                        Image {anchors.fill:parent;anchors.margins:4;source:modelData.thumb||"";fillMode:Image.PreserveAspectFit;asynchronous:true}
                                        BodyText {anchors.centerIn:parent;visible:!modelData.thumb;text:modelData.denomination;color:modelData.owned?root.green:root.muted;font.pixelSize:12}
                                        TapHandler {enabled:!!modelData.thumb;onTapped:{enlarged.source=modelData.thumb;zoom.open()}}
                                    }
                                }
                                ProgressBar {
                                    Layout.fillWidth: true
                                    value: root.linked.goals ? root.linked.completed/root.linked.goals:0
                                }
                                MutedText { text: root.linked.variants ? root.linked.position+". sırada · "+targetText(root.linked):"Atlas eşleşmesi bekleniyor."; Layout.fillWidth: true }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "Koleksiyon Değerleri"; Layout.fillWidth: true }
                                MutedText { text: "Tahmini piyasa değeri ("+backend.stats.base+")" }
                                Label { text: root.displayValue(); color: root.ink; font.pixelSize: 25; font.bold: true }
                                MutedText { text: (backend.stats.valued || 0)+" / "+(backend.stats.total || 0)+" parça değerli"; Layout.fillWidth: true }
                            }
                        }
                        Card {
                            Layout.fillWidth: true; Layout.preferredHeight: 150
                            ColumnLayout {
                                anchors.fill: parent; anchors.margins: 12
                                Heading { text: "İstatistikler"; Layout.fillWidth: true }
                                RowLayout {
                                    Layout.fillWidth:true;spacing:14
                                    Canvas {
                                        id:distribution
                                        Layout.preferredWidth:80; Layout.preferredHeight:80
                                        property real fraction:backend.stats.total?backend.stats.banknotes/backend.stats.total:0
                                        property int total:backend.stats.total
                                        property color emptyColor:root.stroke
                                        onFractionChanged:requestPaint()
                                        onTotalChanged:requestPaint()
                                        onEmptyColorChanged:requestPaint()
                                        onPaint:{
                                            const ctx=getContext("2d")
                                            ctx.clearRect(0,0,width,height)
                                            ctx.lineWidth=12
                                            ctx.beginPath();ctx.arc(40,40,33,0,2*Math.PI)
                                            ctx.strokeStyle=total?root.gold:emptyColor;ctx.stroke()
                                            if(fraction>0){
                                                ctx.beginPath();ctx.arc(40,40,33,-Math.PI/2,2*Math.PI*fraction-Math.PI/2)
                                                ctx.strokeStyle=root.blue;ctx.stroke()
                                            }
                                        }
                                        BodyText {anchors.centerIn:parent;text:distribution.total}
                                    }
                                    ColumnLayout {
                                        BodyText {text:"Banknot  "+backend.stats.banknotes}
                                        BodyText {text:"Madeni  "+backend.stats.coins;color:root.gold}
                                    }
                                }
                            }
                        }
                    }
                }

                // Independent catalog; user inventory is never the denominator.
                RowLayout {
                    spacing: 12
                    Card {
                        Layout.preferredWidth: 320; Layout.fillHeight: true
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 14; spacing: 9
                            Heading { text: "Dünya Paraları Atlası"; Layout.fillWidth: true }
                            MutedText { text: "Ülkeler ve geçmiş/güncel seriler"; Layout.fillWidth: true }
                            RowLayout {
                                Action { text: "Tümü"; primary: root.kind==="all"; onClicked: {root.kind="all";root.applyFilters()} }
                                Action { text: "Banknot"; primary: root.kind==="banknote"; onClicked: {root.kind="banknote";root.applyFilters()} }
                                Action { text: "Madeni"; primary: root.kind==="coin"; onClicked: {root.kind="coin";root.applyFilters()} }
                            }
                            ListView {
                                id: seriesList
                                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 5
                                model: backend.series
                                delegate: Rectangle {
                                    id: seriesTile
                                    required property var modelData
                                    width: seriesList.width; height: 78; radius: 8
                                    color: root.series.id===modelData.id?root.blue:root.inner
                                    ColumnLayout {
                                        anchors.fill: parent; anchors.margins: 9
                                        BodyText { text: seriesTile.modelData.country+" · "+seriesTile.modelData.currency; color: root.series.id===seriesTile.modelData.id?"white":root.ink; Layout.fillWidth: true }
                                        MutedText { text: seriesTile.modelData.title+" · "+(seriesTile.modelData.start_year || "Yıl bilinmiyor"); color: root.series.id===seriesTile.modelData.id?"#e7edff":root.muted; Layout.fillWidth: true }
                                    }
                                    TapHandler { onTapped: backend.selectSeries(seriesTile.modelData.id) }
                                }
                                Label { anchors.centerIn: parent; visible: seriesList.count===0; text: "Katalog kaydı bulunmuyor."; color: root.muted }
                            }
                            Action {text:"Numista’da ara"; Layout.fillWidth:true;onClicked:{remoteQuery.text=search.text;remote.open()}}
                            Action { text: "Katalog JSON içe aktar"; primary: true; Layout.fillWidth: true; onClicked: catalogDialog.open() }
                        }
                    }
                    Card {
                        Layout.fillWidth: true; Layout.fillHeight: true
                        ColumnLayout {
                            anchors.fill: parent; anchors.margins: 16; spacing: 10
                            Heading { text: root.series.id ? root.series.country+" — "+root.series.title:"Emisyon serileri"; font.pixelSize: 24; Layout.fillWidth: true }
                            MutedText { text: root.series.id ? (root.series.description || "")+"\n"+(root.series.start_year || "?")+" – "+(root.series.end_year || "?")+" · "+(root.series.coverage==="complete"?"Tam katalog beyanı":"Kısmi katalog") : "Atlas verisi kişisel koleksiyondan bağımsızdır. Eşleşen seri bulunamadı. Aramayı veya filtreleri değiştirin."; Layout.fillWidth: true }
                            MutedText { text: root.series.source_url ? "Kaynak beyanı: "+root.series.source_url+" · "+root.series.checked_on : ""; Layout.fillWidth: true; visible: !!root.series.id }
                            BodyText {text:targetText(backend.extra.summary)+" · "+backend.extra.summary.variants_owned+"/"+backend.extra.summary.targets+" varyant"; Layout.fillWidth:true}
                            RowLayout {
                                TextField {id:asOf;placeholderText:"YYYY-AA-GG";Layout.preferredWidth:132;maximumLength:10;onAccepted:backend.atlasDate(text)}
                                Action {text:"Tarihe bak";onClicked:backend.atlasDate(asOf.text)}
                                Action {text:"Bugün";onClicked:{asOf.clear();backend.atlasDate("")}}
                                BodyText {text:backend.extra.atlas_day||"Bugün";color:root.gold}
                            }
                            RowLayout {
                                ComboBox {id:ownership; model:["Tüm kupürler","Eksikler","Koleksiyonumda","İstisnalar"]}
                                ComboBox {id:circulation;model:["Tüm dönemler","Tedavülde","Tedavülden kalkmış","Doğrulanmadı","Sadece koleksiyonluk","Henüz tedavülde değil","Durum yeniden doğrulanmalı"]}
                            }
                            ListView {
                                id: variantList
                                Layout.fillWidth: true; Layout.fillHeight: true; clip: true; spacing: 9
                                model: backend.variants.filter(v=>(ownership.currentIndex===0 || (ownership.currentIndex===1 ? !v.owned && !v.excluded : ownership.currentIndex===2?v.owned>0:!!v.excluded)) && (circulation.currentIndex===0 || v.status.startsWith(circulation.currentText)))
                                delegate: Rectangle {
                                    id: variantTile
                                    required property var modelData
                                    width: variantList.width; height: 120; radius: 9; color: root.inner
                                    RowLayout {
                                        anchors.fill: parent; anchors.margins: 12
                                        Rectangle {
                                            visible:root.width>=1300; Layout.preferredWidth: 100; Layout.fillHeight: true; radius: 8; color: root.panel
                                            Image {anchors.fill:parent;source:variantTile.modelData.front||"";fillMode:Image.PreserveAspectFit;asynchronous:true}
                                            Label { visible:!variantTile.modelData.front; anchors.centerIn: parent; color: root.gold; text: variantTile.modelData.denomination; font.pixelSize: 24; font.bold: true }
                                        }
                                        ColumnLayout {
                                            Layout.fillWidth: true
                                            Heading { text: variantTile.modelData.title; Layout.fillWidth: true }
                                            BodyText { text: variantTile.modelData.status+" · "+(variantTile.modelData.issue_date || "İhraç tarihi bilinmiyor"); Layout.fillWidth: true }
                                            MutedText { text: (variantTile.modelData.owned>0?"Koleksiyonda "+variantTile.modelData.owned+" adet":"Koleksiyonda yok")+(variantTile.modelData.excluded?" · istisna":"")+(variantTile.modelData.front?" · iki yüz":variantTile.modelData.external?.length?" · dış kaynak":" · görsel eksik"); Layout.fillWidth: true }
                                        }
                                        Action {text:"Detay";onClicked:{variantInfo.entry=variantTile.modelData;variantInfo.open()}}
                                        Action {text:"İste";visible:!variantTile.modelData.owned;onClicked:{wish.entry=variantTile.modelData;wish.open()}}
                                        Action {
                                            text: root.width<1300?"Ekle":"Koleksiyona ekle"; primary: true
                                            onClicked: root.openEditor({variant_id:variantTile.modelData.id,country:variantTile.modelData.country,currency:variantTile.modelData.currency,denomination:variantTile.modelData.denomination,kind:variantTile.modelData.kind})
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                Card {
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: 20; spacing: 12
                        RowLayout {
                            Heading { text:"Değer Analizi";font.pixelSize:24;Layout.fillWidth:true }
                            Action {text:"ECB kurlarını güncelle";onClicked:backend.run("fx",{})}
                        }
                        MutedText { text: "Değerlemeler parça başına ve kaynak belirterek kaydedilir. En son girilen tarihli kurlar toplamda kullanılır. Kuru eksik olanlar dışarıda kalır."; Layout.fillWidth: true }
                        ComboBox { id: estimateItem; Layout.fillWidth: true; model: backend.items.map(i=>i.country+" · "+i.denomination+" "+i.currency+" · "+(i.serial||i.year||i.id.slice(0,6))); enabled: backend.items.length>0 }
                        TextField { id: estimateAmount; Layout.fillWidth: true; placeholderText: "Parça başına tahmini tutar" }
                        TextField { id: estimateCurrency; Layout.fillWidth: true; text: "TRY"; placeholderText: "Değerleme para birimi" }
                        TextField {id:gradeNote;visible:valType.currentIndex!==2;Layout.fillWidth:true;placeholderText:"Kondisyonun değere etkisi (isteğe bağlı)";maximumLength:500}
                        TextField { id: estimateSource; Layout.fillWidth: true; placeholderText: "Kaynak veya kişisel tahmin açıklaması" }
                        RowLayout {
                            ComboBox {id:valType;model:["Piyasa tahmini","Alış bedeli","1 birimin TL karşılığı"]}
                            TextField {id:valDate;text:backend.extra.today;placeholderText:"YYYY-AA-GG"}
                            Action {text:"Kaydet";primary:true;enabled:valType.currentIndex===2 || estimateItem.currentIndex>=0
                                onClicked:backend.run(valType.currentIndex===2?"rate":"valuation",{id:valType.currentIndex===2?"":backend.items[estimateItem.currentIndex].id,kind:valType.currentIndex===1?"purchase":"estimate",date:valDate.text,amount:estimateAmount.text,code:estimateCurrency.text,source:estimateSource.text,grade_note:gradeNote.text})}
                        }
                        ListView {
                            id:trend; Layout.fillWidth:true;Layout.preferredHeight:105;orientation:ListView.Horizontal;spacing:10;clip:true
                            property string selectedId:backend.items[estimateItem.currentIndex]?.id||""
                            model:backend.extra.history.filter(x=>x.item_id===selectedId && x.kind==="estimate" && x.currency===estimateCurrency.text.toUpperCase()).reverse()
                            property real peak:model.reduce((prev,v)=>Math.max(prev,Number(v.amount)),0)
                            visible:count>0
                            delegate:Column {
                                required property var modelData
                                width:96;spacing:3
                                BodyText {text:modelData.amount+" "+modelData.currency;font.pixelSize:12;width:parent.width}
                                Item {width:parent.width;height:58
                                    Rectangle {anchors.bottom:parent.bottom;width:parent.width-12;radius:4;color:root.blue;height:trend.peak?parent.height*Number(modelData.amount)/trend.peak:0}
                                }
                                MutedText {text:modelData.dated}
                            }
                        }
                        BodyText {text:"Alış bedeli toplamı · "+(backend.stats.purchase||"—")+" "+backend.stats.base+"   ("+backend.stats.purchase_count+" parça)"}
                        ListView {
                            Layout.fillWidth:true;Layout.fillHeight:true;clip:true;spacing:5
                            model:backend.extra.rates.concat(backend.extra.history)
                            delegate:BodyText {width:ListView.view.width;textFormat:Text.PlainText;text:modelData.dated+" · "+(modelData.code?"Kur 1 "+modelData.code+" = "+modelData.amount+" TL":modelData.country+" "+modelData.denomination+" "+modelData.unit+"   "+(modelData.kind==="purchase"?"Alış":"Tahmin")+" "+modelData.amount+" "+modelData.currency)+" · "+modelData.source+(modelData.code?"":"\n"+(modelData.grade_at_date||"Kondisyon bilinmiyor")+"  "+(modelData.grade_note||"")+"  ·  "+(modelData.converted===null?"Tarihsel kur eksik":modelData.converted+" "+backend.stats.base+(modelData.rate_day?" · Kur "+modelData.rate_day:"")));wrapMode:Text.Wrap}
                        }
                        Heading { text: "Toplam · "+root.displayValue() }
                        MutedText { text: (backend.stats.valued || 0)+" / "+(backend.stats.total || 0)+" parça "+backend.stats.base+" cinsinden değerlendirildi." }
                        Item { Layout.fillHeight: true }
                    }
                }
                Card {
                    ColumnLayout {
                        anchors.fill: parent; anchors.margins: 20; spacing: 12
                        Heading { text: "Koleksiyon istatistikleri"; font.pixelSize: 24 }
                        BodyText { text: "Ülke: "+backend.stats.countries+" · Eksik varyantı olan seri: "+backend.extra.incomplete+" · Tahmini değer: "+root.displayValue() }
                        BodyText { text: "Toplam fiziksel parça: "+backend.stats.total }
                        BodyText { text: "Banknot: "+backend.stats.banknotes }
                        ProgressBar { Layout.fillWidth: true; value: backend.stats.total?backend.stats.banknotes/backend.stats.total:0 }
                        BodyText { text: "Madeni para: "+backend.stats.coins }
                        ProgressBar { Layout.fillWidth: true; value: backend.stats.total?backend.stats.coins/backend.stats.total:0 }
                        ComboBox {id:groupBy;model:["Ülke","Para birimi","Seriler"]}
                        ListView {
                            Layout.fillHeight:true;Layout.fillWidth:true;clip:true;spacing:6
                            model:groupBy.currentIndex===0?backend.extra.countries:groupBy.currentIndex===1?backend.extra.units:backend.extra.timeline
                            delegate:RowLayout {
                                required property var modelData
                                width:ListView.view.width
                                property var entries:backend.extra.catalog.filter(v=>v.series_id===modelData.id && !v.excluded)
                                property int n:modelData.id?entries.filter(v=>v.owned>0).length:modelData.total
                                property int d:modelData.id?entries.length:backend.stats.total
                                BodyText {Layout.preferredWidth:330;text:modelData.name||modelData.country+" · "+modelData.title}
                                ProgressBar {Layout.fillWidth:true;value:d?n/d:0}
                                BodyText {text:d?n+" / "+d:"—"}
                            }
                        }

                    }
                }
                Tools {
                    page:root.currentPage
                    onSetup:prefs.open()
                    onOpenSeries:function(ident){root.navigate("Dünya Paraları Atlası");backend.selectSeries(ident)}
                    onEdit:function(record,f,b){ root.openEditor(record);editor.front=f;editor.back=b }
                }
            }
            ProgressBar {indeterminate:true;visible:backend.extra.busy;Layout.fillWidth:true}
            Label { text: root.notice; color: root.ink; Layout.fillWidth: true; visible: root.notice.length>0; wrapMode: Text.WordWrap }
        }
    }

    Dialog {
        id: editor
        property var record: ({})
        property var more:[]
        property var removed:[]
        property url front: ""
        property url back: ""
        anchors.centerIn: parent
        width: Math.min(root.width-80,700); modal: true
        title: record.id?"Para kaydını düzenle":"Yeni para kaydı"
        closePolicy: backend.extra.busy?Popup.NoAutoClose:Popup.CloseOnEscape
        contentItem: ColumnLayout {
            spacing: 9
            RowLayout {
                Layout.fillWidth: true
                TextField { id: countryField; placeholderText: "Ülke"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
                TextField { id: currencyField; placeholderText: "Para birimi"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
            }
            RowLayout {
                Layout.fillWidth: true
                TextField { id: denominationField; placeholderText: "Nominal değer"; Layout.fillWidth: true; readOnly: !!editor.record.variant_id }
                ComboBox { id: typeField; model: ["Banknot","Madeni para"]; enabled: !editor.record.variant_id; Layout.fillWidth: true }
                TextField { id: yearField; placeholderText: "Basım yılı (isteğe bağlı)"; Layout.fillWidth: true }
            }
            RowLayout {
                BodyText { text: "Adet" }
                SpinBox { id: quantityField; from: 1; to: 1000000; editable: true }
                ComboBox {
                    id: conditionField
                    Layout.fillWidth: true
                    model: {
                        const options=["Belirtilmedi"].concat(typeField.currentIndex===1?backend.extra.grades.coin:backend.extra.grades.banknote)
                        const old=editor.record.condition
                        if(old && !options.includes(old)) options.push(old)
                        return options
                    }
                }
            }
            RowLayout {
                TextField {id:serial;placeholderText:"Seri numarası";Layout.fillWidth:true}
                TextField {id:mint;placeholderText:"Darphane";Layout.fillWidth:true}
            }
            RowLayout {
                TextField {id:method;placeholderText:"Edinme yöntemi";Layout.fillWidth:true}
                TextField {id:acquired;placeholderText:"Edinme tarihi (YYYY-AA-GG)";Layout.fillWidth:true}
            }
            TextArea { id: notesField; placeholderText: "Kişisel notlar"; Layout.fillWidth: true; Layout.preferredHeight: 65; wrapMode: TextEdit.Wrap }
            RowLayout {
                Layout.fillWidth: true
                Action { text: editor.front.toString()!==""?"Ön yüz seçildi":"Ön yüz seç"; Layout.fillWidth: true; onClicked: frontDialog.open() }
                Action { text: editor.back.toString()!==""?"Arka yüz seçildi":"Arka yüz seç"; Layout.fillWidth: true; onClicked: backDialog.open() }
            }
            RowLayout {
                Action {text:"Ek fotoğraflar ("+editor.more.length+")";onClicked:moreFiles.open()}
                ListView {
                    id:existing;orientation:ListView.Horizontal;clip:true;Layout.fillWidth:true;Layout.preferredHeight:60;spacing:8
                    model:editor.record.id?backend.gallery.filter(v=>editor.removed.indexOf(v.original)<0):[]
                    delegate:Row {
                        required property var modelData
                        Image {width:66;height:55;fillMode:Image.PreserveAspectFit;source:modelData.thumb;asynchronous:true
                            TapHandler {onTapped:{enlarged.source=modelData.url;zoom.open()}}}
                        Action {text:"×";onClicked:editor.removed=editor.removed.concat([modelData.original])}
                    }
                }
            }
            ProgressBar {visible:backend.extra.busy;indeterminate:true;Layout.fillWidth:true}
            MutedText { text: "Fotoğraflar yerel arşive kopyalanır; PNG, JPEG ve WebP desteklenir. Katalog eşleşmesi zorunlu değildir."; Layout.fillWidth: true }
            MutedText { text: root.notice; Layout.fillWidth: true; visible: root.notice.length>0 }
            RowLayout {
                Layout.alignment: Qt.AlignRight
                Action { text: "Vazgeç"; enabled:!backend.extra.busy; onClicked: editor.close() }
                Action {
                    text: "Kaydet"; primary: true;enabled:!backend.extra.busy
                    onClicked: {
                        backend.run("save",{record:{id:editor.record.id || "",variant_id:editor.record.variant_id || "",
                                     country:countryField.text,currency:currencyField.text,denomination:denominationField.text,
                                     kind:typeField.currentIndex===1?"coin":"banknote",year:yearField.text,
                                     serial:serial.text,mint:mint.text,method:method.text,acquired:acquired.text,quantity:quantityField.value,condition:conditionField.currentText,notes:notesField.text},
                                     front:editor.front.toString(),back:editor.back.toString(),more:editor.more,removed:editor.removed})
                    }
                }
            }
        }
    }
    Files.FileDialog {id:moreFiles;fileMode:Files.FileDialog.OpenFiles;title:"Ek fotoğraflar";nameFilters:["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"];onAccepted:editor.more=Array.from(selectedFiles,x=>x.toString())}
    Files.FileDialog { id: frontDialog; title: "Ön yüz fotoğrafı"; nameFilters: ["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"]; onAccepted: editor.front=selectedFile }
    Files.FileDialog { id: backDialog; title: "Arka yüz fotoğrafı"; nameFilters: ["Fotoğraflar (*.jpg *.jpeg *.png *.webp)"]; onAccepted: editor.back=selectedFile }
    Files.FileDialog { id: catalogDialog; title: "Katalog veri paketi"; nameFilters: ["JSON (*.json)"]; onAccepted: backend.run("catalog",{url:selectedFile.toString()}) }
    Dialog {
        id: zoom
        anchors.centerIn: parent; width: root.width*0.86; height: root.height*0.82; modal: true; title: "Para fotoğrafı"
        standardButtons: Dialog.Close
        onOpened:{magnify.value=1;viewport.contentX=0;viewport.contentY=0}
        contentItem:ColumnLayout {
            Flickable {
                id:viewport;Layout.fillWidth:true;Layout.fillHeight:true;clip:true
                contentWidth:width*magnify.value;contentHeight:height*magnify.value
                Image { id: enlarged;width:viewport.contentWidth;height:viewport.contentHeight; fillMode: Image.PreserveAspectFit; asynchronous: true;autoTransform:true }
            }
            RowLayout {
                Action {text:"Sığdır";onClicked:magnify.value=1}
                Slider {id:magnify;from:1;to:6;value:1;Layout.fillWidth:true}
                BodyText {text:Math.round(magnify.value*100)+"%"}
            }
        }
    }
    Dialog {
        id: deleteDialog; width: 410
        anchors.centerIn: parent; modal: true; title: "Para kaydını sil"
        standardButtons: Dialog.Yes | Dialog.No
        contentItem: BodyText { text: "Seçili kişisel koleksiyon kaydı silinsin mi?"; wrapMode: Text.WordWrap }
        onAccepted: { if (root.item.id) backend.remove(root.item.id) }
    }

    Files.FileDialog {
        id:exportFile; fileMode:Files.FileDialog.SaveFile;nameFilters:["Excel (*.xlsx)","PDF (*.pdf)","CSV (*.csv)"]
        defaultSuffix:["xlsx","pdf","csv"][selectedNameFilter.index]
        onAccepted:backend.run("report",{url:selectedFile.toString()})
    }
    Files.FolderDialog {
        id:locationPicker;title:"Koleksiyonun ve fotoğrafların kaydedileceği üst klasör"
        onAccepted:locationChoice.text=selectedFolder.toString()
    }
    Dialog {
        id:prefs;title:"Koleksiyon tercihleri";width:540;modal:true;anchors.centerIn:parent

        onOpened:{locationChoice.text="";collectionName.text=backend.extra.name;automatic.checked=backend.extra.auto;allowPhone.checked=backend.extra.phone_allowed;onlineRates.checked=backend.extra.auto_fx;baseUnit.currentIndex=Math.max(0,baseUnit.model.indexOf(backend.stats.base));darkOption.checked=backend.dark}
        ColumnLayout {
            width:parent.width
            TextField {id:collectionName;placeholderText:"Koleksiyon adı";Layout.fillWidth:true}
            CheckBox {id:darkOption;text:"Koyu tema"}
            CheckBox {id:allowPhone;text:"QR kodla yerel telefon aktarımına izin ver"}
            CheckBox {id:automatic;text:"Günün ilk açılışında yedek al"}
            BodyText {text:"Toplamların gösterileceği para birimi"}
            ComboBox {id:baseUnit;model:["TRY","EUR","USD","GBP","CHF","JPY","CAD","AUD","CNY","AZN"];Layout.fillWidth:true}
            CheckBox {id:onlineRates;text:"Açılışta günde bir ECB kurlarını güncelle"}
            MutedText {text:"Koleksiyon ve fotoğraf klasörü";Layout.fillWidth:true}
            RowLayout {
                TextField {id:locationChoice;readOnly:true;placeholderText:backend.extra.location;Layout.fillWidth:true}
                Action {text:"Klasör seç";onClicked:locationPicker.open()}
            }
            MutedText {text:locationChoice.text?"Onayladığınızda koleksiyon ve fotoğraflar seçilen klasörün MonetraData alt klasörüne kopyalanır. Eski kopya ve yedekler yerinde kalır.":"Telefon aktarımı yalnızca QR oluşturduğunuzda açılır.";Layout.fillWidth:true}
            RowLayout {
                Layout.alignment:Qt.AlignRight
                Action {text:"Vazgeç";onClicked:prefs.reject()}
                Action {text:"Kaydet";primary:true;onClicked:prefs.accept()}
            }
        }
        onAccepted:{backend.setDark(darkOption.checked);backend.run("setup",{name:collectionName.text,auto:automatic.checked,phone_allowed:allowPhone.checked,base:baseUnit.currentText,auto_fx:onlineRates.checked});if(locationChoice.text)backend.run("relocate",{url:locationChoice.text})}
    }
    Dialog {
        id:wish;property var entry:({});title:"İstek listesine ekle";width:420;modal:true;anchors.centerIn:parent
        standardButtons:Dialog.Ok|Dialog.Cancel
        onOpened:{budget.clear();wishNotes.clear();priority.currentIndex=1}
        ColumnLayout {
            width:parent.width
            BodyText {text:wish.entry.title||""}
            TextField {id:budget;placeholderText:"Bütçe (TL)";Layout.fillWidth:true}
            ComboBox {id:priority;model:["Düşük","Normal","Yüksek"]}
            TextField {id:wishNotes;placeholderText:"Notlar";Layout.fillWidth:true}
        }
        onAccepted:backend.run("wish",{id:entry.id,budget:budget.text,priority:priority.currentText,notes:wishNotes.text})
    }
    Dialog {
        id:variantInfo;property var entry:({});title:entry.title||"";width:550;modal:true;anchors.centerIn:parent
        property bool online: false
        property var personal: ({})
        property bool own: false
        property var faces: own ? personal : entry
        onOpened: personal=backend.atlasPhotos(entry.id||"")
        onClosed: {online=false;own=false;personal=({})}
        onEntryChanged: online=false
        standardButtons:Dialog.Close
        ColumnLayout {
            width:parent.width
            Heading {text:root.series.title||""}
            Action {
                visible:!!variantInfo.personal.front || !!variantInfo.personal.back
                text:variantInfo.own?"Kataloğa dön":"Kendi fotoğraflarım"
                onClicked:{variantInfo.online=false;variantInfo.own=!variantInfo.own}
            }
            Action {
                visible:!variantInfo.own && !!variantInfo.entry.previewable
                text:variantInfo.online?"Görselleri gizle":"Çevrimiçi görüntüle"
                onClicked:variantInfo.online=!variantInfo.online
            }
            RowLayout {
                visible:variantInfo.online
                Repeater {
                    model:variantInfo.online ? variantInfo.entry.external : []
                    Item {
                        Layout.preferredWidth:variantInfo.entry.external.length===1?490:245
                        Layout.preferredHeight:125
                        Image {
                            id:remoteImage
                            anchors.fill:parent
                            source:modelData
                            asynchronous:true
                            fillMode:Image.PreserveAspectFit
                            TapHandler {
                                enabled:remoteImage.status===Image.Ready
                                onTapped:{enlarged.source=remoteImage.source;zoom.open()}
                            }
                        }
                        MutedText {
                            anchors.centerIn:parent
                            visible:remoteImage.status!==Image.Ready
                            text:remoteImage.status===Image.Error?"Görsel yüklenemedi":"Yükleniyor…"
                        }
                    }
                }
            }
            RowLayout {
                visible:!!variantInfo.faces.front || !!variantInfo.faces.back
                Repeater {
                    model:["front","back"]
                    Image {
                        Layout.preferredWidth:245;Layout.preferredHeight:125
                        asynchronous:true;source:variantInfo.faces[modelData]||"";fillMode:Image.PreserveAspectFit
                        TapHandler {enabled:!!variantInfo.faces[modelData];onTapped:{enlarged.source=variantInfo.faces[modelData+"_original"]||variantInfo.faces[modelData]||"";zoom.open()}}
                    }
                }
            }
            RowLayout {
                visible:!variantInfo.own && !!variantInfo.entry.external?.length
                Repeater {
                    model:variantInfo.entry.external||[]
                    Action {text:variantInfo.entry.external?.length===1?(modelData.startsWith("https://en.numista.com/")?"Numista · örnek baskı ↗":"Görsel ↗"):index===0?"Ön yüz ↗":"Arka yüz ↗";onClicked:Qt.openUrlExternally(modelData)}
                }
            }
            RowLayout {
                visible:!variantInfo.own && !!variantInfo.entry.license_url
                Action {text:"Ön yüz ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.front_source)}
                Action {text:"Arka yüz ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.back_source)}
                Action {visible:!variantInfo.own && !!variantInfo.entry.back_rights && variantInfo.entry.back_rights!==variantInfo.entry.license_url;text:"Arka lisans ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.back_rights)}
                Action {text:"Lisans ↗";onClicked:Qt.openUrlExternally(variantInfo.entry.license_url)}
            }
            MutedText {text:(variantInfo.entry.credit||"")+"  "+(variantInfo.entry.license||"");textFormat:Text.PlainText;Layout.fillWidth:true;visible:!variantInfo.own && !!variantInfo.entry.credit}
            ScrollView {Layout.fillWidth:true;Layout.preferredHeight:108;visible:!!variantInfo.entry.facts
                TextArea {text:variantInfo.entry.facts||"";readOnly:true;wrapMode:TextEdit.Wrap;textFormat:TextEdit.PlainText}
            }
            Action {visible:!!variantInfo.entry.detail_url;text:"Ayrıntı kaynağı";onClicked:Qt.openUrlExternally(variantInfo.entry.detail_url)}
            BodyText {text:root.series.issuer||"İhraç kurumu bilinmiyor"}
            BodyText {text:(backend.extra.atlas_day||"Bugün")+" · "+(variantInfo.entry.status||"")}
            BodyText {text:"İhraç "+(variantInfo.entry.issue_date||"—")+"   Son geçerli gün "+(variantInfo.entry.legal_until||"—")}
            BodyText {text:"Değişim sonu "+(variantInfo.entry.exchange_until||"—")+"   Katalog "+(variantInfo.entry.catalog_number||"—")}
            MutedText {text:variantInfo.entry.description||root.series.description||"";Layout.fillWidth:true;textFormat:Text.PlainText}
            Action {
                text:variantInfo.entry.excluded?"Seri hedefine geri al":"Seri hedefinden çıkar"
                onClicked:{backend.run("exclude",{id:variantInfo.entry.id,excluded:!variantInfo.entry.excluded});variantInfo.close()}
            }
            Action {text:"Kaynağı aç · "+(variantInfo.entry.checked_on||"");onClicked:Qt.openUrlExternally(variantInfo.entry.source_url)}
        }
    }

    Dialog {
        id:advanced;width:450;anchors.centerIn:parent;modal:true;title:"Birlikte filtrele"
        property bool hasFilters:false
        function clearFilters(){ for (let field of [fc,fu,fd,fy,fs,ft,fg])field.clear();hasFilters=false;backend.narrow({}) }
        standardButtons:Dialog.Ok|Dialog.Cancel
        ColumnLayout {
            width:parent.width
            TextField {id:fc;placeholderText:"Ülke";Layout.fillWidth:true}
            TextField {id:fu;placeholderText:"Birim";Layout.fillWidth:true}
            TextField {id:fd;placeholderText:"Değer";Layout.fillWidth:true}
            TextField {id:fy;placeholderText:"Yıl";Layout.fillWidth:true}
            TextField {id:fs;placeholderText:"Seri";Layout.fillWidth:true}
            TextField {id:ft;placeholderText:"Tedavül durumu";Layout.fillWidth:true}
            TextField {id:fg;placeholderText:"Kondisyon";Layout.fillWidth:true}
            Action {text:"Filtreleri kaldır";onClicked:{advanced.clearFilters();advanced.close()}}
        }
        onAccepted:{hasFilters=true;backend.narrow({country:fc.text,currency:fu.text,denomination:fd.text,year:fy.text,series:fs.text,status:ft.text,condition:fg.text})}
    }
    Dialog {
        id:linkDialog;width:580;anchors.centerIn:parent;modal:true;title:"Katalog bağlantısı"
        standardButtons:Dialog.Ok|Dialog.Cancel
        onOpened:choices.currentIndex=0
        ColumnLayout {
            width:parent.width
            MutedText {text:"Aynı tür ve değerdeki kayıtlardan birini seçin. Ülke ve birim seçilen kayda göre güncellenecek.";Layout.fillWidth:true}
            ComboBox {
                id:choices;Layout.fillWidth:true;textRole:"label"
                model:[{label:"Bağlantıyı kaldır",id:""}].concat(backend.extra.catalog.filter(v=>v.kind===root.item.kind && v.denomination===root.item.denomination))
            }
        }
        onAccepted:backend.run("link",{item:root.item.id,variant:choices.model[choices.currentIndex].id})
    }

    Dialog {
        id:remote; title:"Numista · Çevrimiçi katalog";modal:true;anchors.centerIn:parent;width:Math.min(root.width-70,820);height:Math.min(root.height-60,670)
        property var responseData:backend.extra.online
        function requestPage(page){backend.run("online",{query:remoteQuery.text,category:remoteKind.currentIndex?"coin":"banknote",page:page})}
        contentItem:ColumnLayout {
            MutedText {Layout.fillWidth:true;text:"Yalnızca yazdığınız sorgu, tür ve sayfa Numista’ya iletilir. API anahtarınızın kotası kullanılır. Sonuçlar otomatik kaydedilmez."}
            RowLayout {
                TextField {id:remoteQuery;Layout.fillWidth:true;placeholderText:"Örn. Azerbaijan 20 manat";maximumLength:120}
                ComboBox {id:remoteKind;model:["Banknot","Madeni para"]}
                Action {primary:true;text:"Ara";enabled:!backend.extra.busy && remoteQuery.text.trim().length>0;onClicked:remote.requestPage(1)}
            }
            ProgressBar {visible:backend.extra.busy;indeterminate:true;Layout.fillWidth:true}
            MutedText {text:root.notice;Layout.fillWidth:true}
            BodyText {text:remote.responseData.query?remote.responseData.query+" · "+remote.responseData.total+" sonuç":"";Layout.fillWidth:true}
            ListView {
                id:onlineRows;model:remote.responseData.rows||[];clip:true;Layout.fillWidth:true;Layout.fillHeight:true;spacing:8
                delegate:RowLayout {
                    required property var modelData
                    width:onlineRows.width
                    ColumnLayout {
                        Layout.fillWidth:true
                        BodyText {text:modelData.title;Layout.fillWidth:true}
                        MutedText {text:modelData.issuer+" · "+modelData.years+" · N° "+modelData.id;Layout.fillWidth:true}
                    }
                    Action {text:"Numista’da aç";onClicked:Qt.openUrlExternally(modelData.url)}
                }
            }
            RowLayout {
                enabled:!backend.extra.busy && remoteQuery.text===remote.responseData.query && remote.responseData.category===(remoteKind.currentIndex?"coin":"banknote")
                Action {text:"Önceki";enabled:remote.responseData.page>1;onClicked:remote.requestPage(remote.responseData.page-1)}
                BodyText {text:"Sayfa "+(remote.responseData.page||1)}
                Action {text:"Sonraki";enabled:remote.responseData.page*20<remote.responseData.total;onClicked:remote.requestPage(remote.responseData.page+1)}
                Item {Layout.fillWidth:true}
            }
            Action {text:"Kapat";onClicked:remote.close()}
        }
    }
}
