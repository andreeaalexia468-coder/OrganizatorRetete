import customtkinter as ctk
from tkinter import messagebox
import requests
from api import cauta_dupa_ingredient, detalii_reteta

from clase import Ingredient, Pas, Reteta
from gestionare_retete import GestionareRetete
from salvare_date import incarca_retete, salveaza_retete

from PIL import Image
from pathlib import Path

# Configurarea aspectului
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class AplicatieRetete(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Organizator de retete")
        self.geometry("1100x720")
        self.minsize(850, 600)

        self.verde = "#315E5C"
        self.verde_inchis = "#CA5323"
        self.crem = "#EEEDD9"
        self.text = "#263C35"

        # Culori de accent
        self.olive = "#AFB171"
        self.portocaliu = "#E6B545"
        self.mustar = "#D086AB"
        self.albastru_deschis = "#8ca1a6"
        self.albastru = "#8CBBBA"
        self.text_secundar = "#805e5d"
        self.text_alternativ = "#66B2A0B"

        # Initializarea backend-ului existent
        self.gestiune = GestionareRetete()
        self.gestiune.retete = incarca_retete()

        self.configure(fg_color=self.crem)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.creeaza_meniu()
        self.creeaza_zona()
        self.acasa()

    # MENIUL LATERAL

    def creeaza_meniu(self):
        self.meniu = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=self.verde
        )
        self.meniu.grid(row=0, column=0, sticky="nsew")
        self.meniu.grid_propagate(False)

        ctk.CTkLabel(
            self.meniu,
            text="RECIPE\nORGANIZER",
            font=("Sa Cinta", 27, "bold"),
            text_color=self.olive
        ).pack(pady=(45, 50))

        butoane = [
            ("Acasa", self.acasa),
            ("Adauga reteta", self.adauga),
            ("Retetele mele", self.afiseaza),
            ("Cauta reteta", self.cauta),
            ("Cauta online", self.cauta_online)
        ]

        for nume, functie in butoane:
            ctk.CTkButton(
                self.meniu,
                text=nume,
                command=functie,
                height=48,
                corner_radius=10,
                fg_color="transparent",
                hover_color=self.verde_inchis,
                text_color=self.crem,
                font=("Handserif", 15),
                anchor="w"
            ).pack(fill="x", padx=18, pady=7)

        ctk.CTkLabel(
            self.meniu,
            text="Organizeaza. Gateste. Bucura-te.",
            font=("Oceanside Typewriter", 9),
            text_color=self.mustar
        ).pack(side="bottom", pady=25)

    # ZONA PRINCIPALA

    def creeaza_zona(self):
        self.zona = ctk.CTkFrame(
            self,
            fg_color=self.crem,
            corner_radius=0
        )
        self.zona.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=30,
            pady=25
        )

    def curata_zona(self):
        for widget in self.zona.winfo_children():
            widget.destroy()

    def titlu_pagina(self, titlu, descriere):
        ctk.CTkLabel(
            self.zona,
            text=titlu,
            font=("KG Makes You Stronger", 55, "bold"),
            text_color=self.portocaliu
        ).pack(anchor="w", pady=(10, 5))

        ctk.CTkLabel(
            self.zona,
            text=descriere,
            font=("Oceanside Typewriter", 14),
            text_color=self.mustar
        ).pack(anchor="w", pady=(0, 25))

    # PAGINA PRINCIPALA

    def acasa(self):
        self.curata_zona()

        self.titlu_pagina(
            "Bine ai venit !",
            "Retetele tale, organizate intr-un singur loc."
        )

        ctk.CTkLabel(
            self.zona,
            text="Ce doresti sa faci astazi?",
            font=("Oceanside Typewriter", 22, "bold"),
            text_color=self.albastru
        ).pack(anchor="w", pady=20)

        actiuni = [
            ("Adauga o reteta", self.adauga),
            ("Vezi retetele mele", self.afiseaza),
            ("Cauta dupa ingredient", self.cauta)
        ]

        for nume, functie in actiuni:
            ctk.CTkButton(
                self.zona,
                text=nume,
                command=functie,
                height=65,
                font=("Oceanside Typewriter", 17),
                corner_radius=12,
                fg_color=self.verde,
                hover_color=self.verde_inchis
            ).pack(fill="x", pady=10)

        ctk.CTkLabel(
            self.zona,
            text=f"Ai {len(self.gestiune.retete)} retete salvate.",
            font=("Oceanside Typewriter", 15),
            text_color=self.mustar
        ).pack(anchor="w", pady=25)

    # ADAUGARE RETETA

    def adauga(self):
        self.curata_zona()

        self.titlu_pagina(
            "Adauga o reteta",
            "Completeaza informatiile despre reteta."
        )


        ctk.CTkLabel(
            self.zona,
            text="Titlul retetei"
        ).pack(anchor="w")

        intrare_titlu = ctk.CTkEntry(
            self.zona,
            placeholder_text="Ex: Clatite",
            height=40
        )
        intrare_titlu.pack(fill="x", pady=(5, 15))

        ctk.CTkLabel(
            self.zona,
            text="Ingrediente (unul pe fiecare linie: nume, cantitate, unitate)"
        ).pack(anchor="w")

        intrare_ingrediente = ctk.CTkTextbox(
            self.zona,
            height=120
        )
        intrare_ingrediente.pack(fill="x", pady=(5, 15))

        ctk.CTkLabel(
            self.zona,
            text="Pasi (descriere | ingrediente folosite)"
        ).pack(anchor="w")

        intrare_pasi = ctk.CTkTextbox(
            self.zona,
            height=120
        )
        intrare_pasi.pack(fill="x", pady=(5, 10))

        ctk.CTkLabel(
            self.zona,
            text="Exemplu: Amestecam faina si laptele | Faina, Lapte",
            font=("Oceanside Typewriter", 11),
            text_color=self.text_secundar
        ).pack(anchor="w", pady=(0, 10))

        def salveaza():
            try:
                titlu = intrare_titlu.get().strip()

                if not titlu:
                    raise ValueError("Introdu titlul retetei.")

                ingrediente = []

                linii = intrare_ingrediente.get(
                    "1.0", "end-1c"
                ).strip().splitlines()

                for linie in linii:
                    if not linie.strip():
                        continue

                    parti = linie.split(",")

                    if len(parti) != 3:
                        raise ValueError(
                            "Introdu ingredientele astfel: nume, cantitate, unitate."
                        )

                    nume, cantitate, unitate = parti

                    ingredient = Ingredient(
                        nume.strip(),
                        float(cantitate.strip()),
                        unitate.strip()
                    )

                    ingrediente.append(ingredient)

                if not ingrediente:
                    raise ValueError("Introdu cel putin un ingredient.")

                pasi = []

                linii_pasi = intrare_pasi.get(
                    "1.0", "end-1c"
                ).strip().splitlines()

                for i, linie in enumerate(linii_pasi):
                    if not linie.strip():
                        continue

                    if "|" not in linie:
                        raise ValueError(
                            "Fiecare pas trebuie sa contina | intre descriere si ingrediente."
                        )

                    descriere, lista = linie.split("|", 1)

                    ingrediente_folosite = [
                        nume.strip()
                        for nume in lista.split(",")
                        if nume.strip()
                    ]

                    pas = Pas(
                        i + 1,
                        descriere.strip(),
                        ingrediente_folosite
                    )

                    pasi.append(pas)

                if not pasi:
                    raise ValueError("Introdu cel putin un pas.")

                reteta = Reteta(titlu, ingrediente, pasi)

                self.gestiune.adauga_reteta(reteta)
                salveaza_retete(self.gestiune.retete)

                messagebox.showinfo(
                    "Succes",
                    "Reteta a fost salvata!"
                )

                self.afiseaza()

            except ValueError as eroare:
                messagebox.showerror("Eroare", str(eroare))

        ctk.CTkButton(
            self.zona,
            text="Salveaza reteta",
            command=salveaza,
            height=45,
            fg_color=self.verde,
            hover_color=self.verde_inchis
        ).pack(pady=12)

    # AFISAREA RETETELOR



    def afiseaza(self):
        self.curata_zona()

        self.titlu_pagina(
            "Retetele mele",
            "Toate retetele salvate."
        )

        if not self.gestiune.retete:
            ctk.CTkLabel(
                self.zona,
                text="Nu exista retete salvate.",
                font=("Oceanside Typewriter", 16),
                text_color=self.text_secundar
            ).pack(pady=30)
            return

        lista = ctk.CTkScrollableFrame(
            self.zona,
            fg_color="transparent"
        )
        lista.pack(fill="both", expand=True)

        for index, reteta in enumerate(self.gestiune.afiseaza_retete()):
            card = ctk.CTkFrame(
                lista,
                fg_color=self.albastru_deschis,
                corner_radius=15
            )
            card.pack(fill="x", padx=5, pady=8)

            ctk.CTkLabel(
                card,
                text=reteta.titlu,
                font=("Oceanside Typewriter", 20, "bold"),
                text_color=self.text
            ).pack(anchor="w", padx=20, pady=15)

            butoane = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )
            butoane.pack(anchor="e", padx=20, pady=(0, 15))

            ctk.CTkButton(
                butoane,
                text="Vezi detalii",
                command=lambda r=reteta: self.detalii(r),
                fg_color=self.verde
            ).pack(side="left", padx=5)

            ctk.CTkButton(
                butoane,
                text="Sterge",
                fg_color=self.teracota,
                hover_color=self.text_alternativ,
                command=lambda i=index: self.sterge(i)
            ).pack(side="left", padx=5)

    # STERGERE RETETA

    def sterge(self, index):
        confirmare = messagebox.askyesno(
            "Confirmare",
            "Esti sigur ca vrei sa stergi aceasta reteta?"
        )

        if confirmare:
            self.gestiune.retete.pop(index)
            salveaza_retete(self.gestiune.retete)

            messagebox.showinfo(
                "Succes",
                "Reteta a fost stearsa!"
            )

            self.afiseaza()


    # DETALII RETETA

    def detalii(self, reteta):
        fereastra = ctk.CTkToplevel(self)
        fereastra.title(reteta.titlu)
        fereastra.geometry("600x600")
        fereastra.grab_set()

        ctk.CTkLabel(
            fereastra,
            text=reteta.titlu,
            font=("Oceanside Typewriter", 25, "bold"),
            text_color=self.text
        ).pack(pady=20)

        continut = ctk.CTkTextbox(
            fereastra,
            width=520,
            height=480
        )
        continut.pack(padx=20, pady=10, fill="both", expand=True)

        continut.insert("end", "INGREDIENTE\n\n")

        for ingredient in reteta.ingrediente:
            continut.insert(
                "end",
                f"- {ingredient.nume}: "
                f"{ingredient.cantitate} {ingredient.unitate}\n"
            )

        continut.insert("end", "\nPASI DE PREPARARE\n\n")

        for pas in reteta.pasi:
            continut.insert(
                "end",
                f"{pas.ordine}. {pas.descriere}\n"
            )

            if pas.ingrediente_folosite:
                continut.insert(
                    "end",
                    "   Ingrediente folosite: "
                    + ", ".join(pas.ingrediente_folosite)
                    + "\n"
                )

            continut.insert("end", "\n")

        continut.configure(state="disabled")

    # CAUTARE DUPA INGREDIENT

    def cauta(self):
        self.curata_zona()

        self.titlu_pagina(
            "Cauta o reteta",
            "Introdu ingredientul dorit."
        )

        intrare = ctk.CTkEntry(
            self.zona,
            placeholder_text="Ex: Faina",
            height=45
        )
        intrare.pack(fill="x", pady=10)

        rezultate = ctk.CTkScrollableFrame(
            self.zona,
            fg_color="transparent"
        )
        rezultate.pack(fill="both", expand=True, pady=15)

        def executa_cautarea():
            for widget in rezultate.winfo_children():
                widget.destroy()

            nume = intrare.get().strip()

            if not nume:
                messagebox.showwarning(
                    "Atentie",
                    "Introdu un ingredient."
                )
                return

            gasite = self.gestiune.cauta_dupa_ingredient(nume)

            if not gasite:
                ctk.CTkLabel(
                    rezultate,
                    text="Nu am gasit nicio reteta.",
                    font=("Handserif", 16)
                ).pack(pady=20)
                return

            for reteta in gasite:
                ctk.CTkButton(
                    rezultate,
                    text=reteta.titlu,
                    height=50,
                    command=lambda r=reteta: self.detalii(r)
                ).pack(fill="x", pady=5)

        ctk.CTkButton(
            self.zona,
            text="Cauta",
            command=executa_cautarea,
            height=42,
            fg_color=self.verde,
            hover_color=self.verde_inchis
        ).pack(pady=10)


    # CAUTARE ONLINE

    def cauta_online(self):
        self.curata_zona()

        self.titlu_pagina(
            "Cauta online",
            "Cauta retete dupa un ingredient."
        )

        intrare = ctk.CTkEntry(
            self.zona,
            placeholder_text="Ex: Chicken",
            height=45
        )
        intrare.pack(fill="x", pady=10)

        rezultate = ctk.CTkScrollableFrame(
            self.zona,
            fg_color="transparent"
        )


        def cauta():
            for widget in rezultate.winfo_children():
                widget.destroy()

            ingredient = intrare.get().strip()

            if not ingredient:
                messagebox.showwarning(
                    "Atentie",
                    "Introdu un ingredient."
                )
                return

            try:
                retete = cauta_dupa_ingredient(ingredient)

                if not retete:
                    ctk.CTkLabel(
                        rezultate,
                        text="Nu am gasit retete."
                    ).pack(pady=20)
                    return

                for reteta in retete:
                    ctk.CTkButton(
                        rezultate,
                        text=reteta["strMeal"],
                        command=lambda r=reteta: self.detalii_online(
                            r["idMeal"]
                        )
                    ).pack(fill="x", pady=5)

            except requests.exceptions.RequestException:
                messagebox.showerror(
                    "Eroare",
                    "Nu s-a putut realiza conexiunea cu API-ul."
                )

        ctk.CTkButton(
            self.zona,
            text="Cauta",
            command=cauta,
            fg_color=self.verde,
            hover_color=self.verde_inchis
        ).pack(pady=10)

        rezultate.pack(fill="both", expand=True, pady=15)

    # DETALII RETETA ONLINE

    def detalii_online(self, id_reteta):
        try:
            reteta = detalii_reteta(id_reteta)

            if reteta is None:
                return

            fereastra = ctk.CTkToplevel(self)
            fereastra.title(reteta["strMeal"])
            fereastra.geometry("600x600")
            fereastra.grab_set()

            ctk.CTkLabel(
                fereastra,
                text=reteta["strMeal"],
                font=("Oceanside Typewriter", 23, "bold"),
                text_color=self.text
            ).pack(pady=20)

            continut = ctk.CTkTextbox(
                fereastra,
                width=520,
                height=480
            )
            continut.pack(
                padx=20,
                pady=10,
                fill="both",
                expand=True
            )

            continut.insert("end", "INGREDIENTE\n\n")

            for i in range(1, 21):
                ingredient = reteta.get(f"strIngredient{i}")
                cantitate = reteta.get(f"strMeasure{i}")

                if ingredient and ingredient.strip():
                    continut.insert(
                        "end",
                        f"- {ingredient}: {cantitate}\n"
                    )

            continut.insert(
                "end",
                "\nINSTRUCTIUNI\n\n"
            )

            continut.insert(
                "end",
                reteta.get("strInstructions", "")
            )

            continut.configure(state="disabled")

        except requests.exceptions.RequestException:
            messagebox.showerror(
                "Eroare",
                "Nu s-au putut obtine detaliile retetei."
            )
