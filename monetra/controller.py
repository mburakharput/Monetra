"""QML bridge. No database queries in presentation code."""
from pathlib import Path
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl
from .storage import Store
from .images import import_photo

class Controller(QObject):
    changed = Signal()
    message = Signal(str)
    def __init__(self, root):
        super().__init__()
        self.root=Path(root)
        self.store=Store(self.root/"collection.sqlite3")
        self.photo_root=self.root/"photos"
        self._dark=self.store.get_setting("theme","dark")!="light"
        self._search=""
        self._kind="all"
        self._sort="new"
        self._items=[]
        self._series=[]
        self._stats={}
        self._selected=""
        self._selected_series=""
        self._variants=[]
        self.refresh()

    def _photo_url(self, rel):
        if not rel:
            return ""
        root=self.photo_root.resolve()
        file=(root/rel).resolve()
        return QUrl.fromLocalFile(str(file)).toString() if file.is_relative_to(root) and file.is_file() else ""

    def present(self,item):
        return {**item, "front_url":self._photo_url(item["front_preview"]), "back_url":self._photo_url(item["back_preview"]),
                "front_original":self._photo_url(item["front_path"]),"back_original":self._photo_url(item["back_path"]),
                "kind_label":"Banknot" if item["kind"]=="banknote" else "Madeni para"}

    def refresh(self):
        self._items=[self.present(r) for r in self.store.items(self._search,self._kind,self._sort)]
        self._series=self.store.series(self._search,self._kind)
        self._stats=self.store.stats()
        if not any(x["id"]==self._selected for x in self._items):
            self._selected=self._items[0]["id"] if self._items else ""
        if not any(x["id"]==self._selected_series for x in self._series):
            self._selected_series=self._series[0]["id"] if self._series else ""
        self._variants=self.store.variants(self._selected_series) if self._selected_series else []
        self.changed.emit()

    @Property(bool,notify=changed)
    def dark(self): return self._dark
    @Property("QVariantList",notify=changed)
    def items(self): return self._items
    @Property("QVariantList",notify=changed)
    def series(self): return self._series
    @Property("QVariantList",notify=changed)
    def variants(self): return self._variants
    @Property("QVariantMap",notify=changed)
    def stats(self): return self._stats
    @Property("QVariantMap",notify=changed)
    def selected(self): return next((x for x in self._items if x["id"]==self._selected),{})
    @Property("QVariantMap",notify=changed)
    def selectedSeries(self): return next((x for x in self._series if x["id"]==self._selected_series),{})
    @Property("QVariantMap",notify=changed)
    def linkedSeries(self):
        return self.store.linked_series(self.selected.get("variant_id"))

    @Slot(bool)
    def setDark(self, value):
        self._dark=value
        self.store.set_setting("theme","dark" if value else "light")
        self.changed.emit()

    @Slot(str,str,str)
    def filter(self, search,kind,sort):
        self._search,self._kind,self._sort=search,kind,sort
        self.refresh()

    @Slot(str)
    def select(self, ident):
        self._selected=ident
        self.changed.emit()

    @Slot(str)
    def selectSeries(self, ident):
        self._selected_series=ident
        self._variants=self.store.variants(ident)
        self.changed.emit()

    @Slot("QVariantMap", QUrl, QUrl, result=bool)
    def save(self, data, front, back):
        try:
            old=next((r for r in self.store.items() if r["id"]==data.get("id")),{})
            for face,url in (("front",front),("back",back)):
                if url.isLocalFile():
                    original,preview=import_photo(url.toLocalFile(),self.photo_root)
                else:
                    original,preview=old.get(face+"_path"),old.get(face+"_preview")
                data[face+"_path"],data[face+"_preview"]=original,preview
            ident=self.store.save_item(data)
            self._selected=ident
            self._search,self._kind="","all"
            self.refresh()
            self.message.emit("Koleksiyon kaydı kaydedildi.")
            return True
        except Exception as exc:
            self.message.emit("Kayıt yapılamadı: "+str(exc))
            return False

    @Slot(str)
    def remove(self, ident):
        try:
            self.store.delete_item(ident)
            self.refresh()
            self.message.emit("Kayıt silindi. Fotoğraf arşivi korundu.")
        except Exception as exc:
            self.message.emit("Silinemedi: "+str(exc))

    @Slot(QUrl)
    def importCatalog(self,url):
        try:
            n=self.store.import_catalog(url.toLocalFile())
            self.refresh()
            self.message.emit(f"Katalog içe aktarıldı ({n} varyant). Kaynakları ayrıca doğrulayın.")
        except Exception as exc:
            self.message.emit("Katalog yüklenemedi: "+str(exc))

    @Slot(str,str,str,str)
    def addEstimate(self, ident, amount, currency, source):
        try:
            self.store.add_valuation(ident,"estimate",amount,currency,source)
            self.refresh()
            self.message.emit("Değerleme kaydedildi.")
        except Exception as exc:
            self.message.emit("Değerleme kaydedilemedi: "+str(exc))
