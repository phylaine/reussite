#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#----------------------------------------
import random # va permetre de mélanger les cartes
import time
import tkinter as tk
from tkinter import messagebox as mb
from tkinter import Button
from tkinter import *
from dataclasses import dataclass
#----------------------------------------
# constantes globales
#----------------------------------------
carre_dim_fen = 1900 # taille de la fenetre en x et y
rangee = 180 # ecart entre le bord verticale de la fenetre et les barres verticales
max_carte=10 # nb de carte distribué par ligne
max_rangee = 6 # nb de colonnes max distribuées
large_carte = 150 # écart horiz entre cartes
haut_carte = 200 # écart vertical
nb_carte=13 # nb de carte par couleur 1-> 13 (R)
reste_plateau = 0 # A initialiser à chaque vérification dans ecart
c_trouve=["tas","posée","écartée"] # libellé des états
c_couleur=["♠","♥","♦","♣"] #9824 9829 9830 9827 libellé des couleurs
duo_carte=[] # On va enregistrer les deux cartes à échanger
#l lib_reste_compteur= "" # libellé affichant les compteurs
global reste_compteur_l  # id du libellé compteurs
inc_reste = 0 # nombre de carte restante à distribuer
titre_app="Réussite"
debug=True
epaisseur=5
reste_compteur=0
max_ligne = 0 # On rempli une rangée et quand on en commence une nouvelle on incrémente tant que pas suffisant
jeu=[]
liste_im=[]
tas_gauche=[] # liste des images du tas gauche
tas_droite=[] # lsite des images du tas droite
prochain_gauche=[0] *4
prochain_droite=[0] *4
plateau=[False] * max_rangee # On va générer un tableau à 2 dim rempli de False
for i in range((max_rangee)): # chaque position est vide, elle passe à True si remplie
	plateau[i] = [False] * max_carte

#----------------------------------------
# Classes
#----------------------------------------
class MyWindow(Tk):

    def __init__(self, titre, geo):
        Tk.__init__(self)
        self.create_menu_bar()

        # TODO: Fill the content of the window

        self.geometry(geo)
        self.title(titre)

    def create_menu_bar(self):
        menu_bar = Menu(self)

        menu_file = Menu(menu_bar, tearoff=0)
        menu_file.add_command(label="_Nouvelle Partie", command=self.do_something)
        menu_file.add_command(label="Open", command=self.open_file)
        menu_file.add_command(label="Save", command=self.do_something)
        menu_file.add_separator()
        menu_file.add_command(label="Exit", command=self.quit)
        menu_bar.add_cascade(label="File", menu=menu_file)

        menu_edit = Menu(menu_bar, tearoff=0)
        menu_edit.add_command(label="Undo", command=self.do_something)
        menu_edit.add_separator()
        menu_edit.add_command(label="Copy", command=self.do_something)
        menu_edit.add_command(label="Cut", command=self.do_something)
        menu_edit.add_command(label="Paste", command=self.do_something)
        menu_bar.add_cascade(label="Edit", menu=menu_edit)

        menu_help = Menu(menu_bar, tearoff=0)
        menu_help.add_command(label="About", command=self.do_about)
        menu_bar.add_cascade(label="Help", menu=menu_help)

        self.config(menu=menu_bar)

    def open_file(self):
        file = askopenfilename(title="Choose the file to open",
                               filetypes=[("PNG image", ".png"), ("GIF image", ".gif"), ("All files", ".*")])
        print(file)

    def do_something(self):
        print("Menu clicked")

    def do_about(self):
        mb.showinfo("My title", "Réussite")

@dataclass(frozen=False)
class Carte(tk.Button):
	def __init__(self, coul, num, master, image):
		super().__init__(master, image=image)
		self.bind("<Enter>", self.on_enter)
		self.bind("<Leave>", self.on_leave)
		self.couleur = coul
		self.numero = num
		self.statut = 0 # 0 1 2 tas plateau ecart
		self.x = 0 # position graphique sur le canvas
		self.y = 0
		#self.ax = 0 #ancienne position x
		#self.ay = 0 #ancienne position y
		self.px = 0 # position indice sur le plateau
		self.py = 0
		self.image = ""
		self.photoimage = image
		self["relief"]="raised"
		self.configure(command=self.deplace)
#----------------------------------------
	def on_enter(self, event):
		# on va vérifier si une autre carte du même type (couleur et numero)
		for i in jeu:
			if i.statut ==1 and self.statut == 1: # sur le plateau
				if i.couleur == self.couleur and i.numero == self.numero and (i.x!=self.x or i.y!=self.y):
					entoure(i)
					time.sleep(0.1)
					fen.update_idletasks()
					entoure(i,False)
					time.sleep(0.1)
					fen.update_idletasks()
					entoure(i)
					break # on a trouvé on quitte la boucle
#----------------------------------------
	def on_leave(self, event):
		# on vérifie si une autre carte identique pour effacer le rectangle
		for i in jeu:
			if i.statut ==1: # sur le plateau
				if i.couleur == self.couleur and i.numero == self.numero and (i.x!=self.x or i.y!=self.y):
					entoure(i,False)
					break
#----------------------------------------
	def souligne(self):
		# affichage d'un rectangle autour de la première carte
		# On balaye le jeu pour trouver le premier écart possible
		global duo_carte
		if debug:
			print("====================")
			print("Entrée dans souligne")
			print("====================")
		if len(duo_carte) == 1: # c'est la première carte
			duo_carte.append(self)
			entoure(self)
			self["state"]="disabled" # on ne pourra pas la choisir de nouveau
			# il faudra la remettre en mode normal après l'échange
		else: # la seconde, on enregistre puis on échange les deux positions
			duo_carte.append(self)
			duo_carte[0].forget_place()
			duo_carte[1].forget_place()
			duo_carte[0].x = duo_carte[1].x,duo_carte[1].x=duo_carte[0].x
			duo_carte[0].y = duo_carte[1].y,duo_carte[1].y=duo_carte[0].y
			duo_carte[0].affiche()
			duo_carte[1].affiche()
			entoure(duo_carte[0], False)
			duo_carte[0][state]="normal"
			btn_melange.configure(command=remplir) # on reprend les déplacement si possible
			btn_melange["text"]="Distribuer"
			for i in len(jeu):
				if jeu[i].statut==1: # sur le plateau
					jeu[i].configure(command=deplace) # le clic déclenche de nouveau deplace pas souligne
			duo_carte=[] # on remet le duo à vide, il nous sert de flag
		#prise_possible=False
		#if debug:
			#mb.showinfo(titre_app,"Souligne")
			#print("Souligne")
		#prise_possible=True
		return
#----------------------------------------
	def rien_ecart(self):
		if debug:
			print("======================")
			print("Entrée dans rien_ecart")
			print("======================")
		mb.showinfo(titre_app,"Rien à écarter")
		reste_plateau= compte()
		if reste_plateau == 0 and inc_reste ==0: # Partie finie
			mb.showinfo(titre_app,"Partie gagnée")
			btn_melange["state"]="disabled"
		elif inc_reste == 0:
			mb.showinfo(titre_app,"On passe au déplacement. Il faut échanger deux cartes, afin d'en rendre une prenable")
			btn_melange["state"]="normal"
			btn_melange["text"]="Déplacement"
			for i in jeu:
				if i.statut==1: # sur le plateau
					if debug:
						print(i["command"])
					i.configure(command=self.souligne) # le clic ne déclenche pas deplace mais souligne
					if debug:
						print(i["command"])
		else:
			btn_melange["state"]="normal"
		return
#----------------------------------------
	def position(self, sx, sy): # position dans plateau[]
		self.px = sx
		self.py = sy

	def efface(self):
		self.place_forget()
		self["state"] = "disabled"
		reste_plateau =compte()
		texte = f"Reste {inc_reste}/{len(jeu)} plateau{reste_plateau}"
		reste_compteur_l.config(text=texte)

	def deplace(self):
		# on va deplacer le boutton de la carte pour le situer sur un tas gauche ou droite
		if debug:
			#mb.showinfo(titre_app,"Ecart")
			print ("===================")
			print ("Entrée dans deplace")
			print ("===================")
		couleur = self.couleur
		face = self.numero # valeur faciale 1->13
		if not ecart(self): # carte cliquée on vérifie quelle est prenable
			mb.showinfo(titre_app,"Carte bloquée ou erronée")
			return False
		if prochain_gauche[couleur] == face:
			if prochain_droite[couleur] == face: # on va choisir droite ou gauche
				if mb.askyesno(title="Choix du côté)", message = "Placer à gauche ?"):
					self.statut = 2 # passe à écartée
					prochain_gauche[couleur] += 1
					self.x = rangee/2 - 62
					self.y = haut_carte *(couleur+1) -80
					self.efface()
					self.affiche()
					plateau[self.py][self.px] = False # on libére la position pour pouvoir s'en resservir
					if verifie_ecart(): # On revérifie si écart encore possible
						return True
					else: # plus rien à écarter on dégrise le bouton Distribuer
						self.rien_ecart()
						return False
				else:
					self.statut = 2 # passe à droite à écartée
					prochain_droite[couleur] -= 1
					self.x = carre_dim_fen - rangee/2 - 62
					self.y = haut_carte * (couleur+1) - 80
					self.efface()
					self.affiche()
					plateau[self.py][self.px] = False # on libére la position pour pouvoir s'en resservir
					if verifie_ecart(): # On revérifie si écart encore possible
						return True
					else: # plus rien à écarter on dégrise le bouton Distribuer
						self.rien_ecart()
						return False
			else: # on place à gauche à écartée
				self.statut = 2 # passe à écartée
				prochain_gauche[couleur] += 1
				self.x = rangee/2 - 62
				self.y = haut_carte *(couleur+1) -80
				self.efface()
				self.affiche()
				plateau[self.py][self.px] = False # on libére la position pour pouvoir s'en resservir
				if verifie_ecart(): # On revérifie si écart encore possible
					return True
				else: # plus rien à écarter on dégrise le bouton Distribuer
					self.rien_ecart()
					return False
		elif prochain_droite[couleur] == face:
			#if debug:
			#	mb.showinfo(titre_app,"Attendu à droite")
			self.statut = 2 # passe à droite à écartée
			prochain_droite[couleur] -= 1
			self.x = carre_dim_fen - rangee/2 - 62
			self.y = haut_carte * (couleur+1) - 80
			self.efface()
			#if debug:
			#	mb.showinfo(titre_app,f"Carte {self.__repr__()}")
			self.affiche()
			plateau[self.py][self.px] = False # on libére la position pour pouvoir s'en resservir
			if verifie_ecart(): # On revérifie si écart encore possible
				return True
			else: # plus rien à écarter on dégrise le bouton Distribuer
				self.rien_ecart()
				return False
		else:
			mb.showinfo(titre_app,"Erreur : carte non-écartable")
			return False

	def affiche(self):
		match self.statut:
			case 0: # tas
				#c.create_image(self.x, self.y , image = self.photoimage)
				return
			case 1: # plateau
				#c.create_image(self.x, self.y , image = self.photoimage)
				#button = Button(fen, image = self.photoimage, command = self.deplace)
				self.place(x=self.x,y=self.y)
				return
			case 2: # ecart
				#button = Button(fen, image = self.photoimage, command = self.deplace)
				#if debug:
				#	mb.showinfo(titre_app,f"Affichage sur écart")
				self.place(x=self.x,y=self.y)
				self.lift()
				return
			case _:
				return

	def __repr__(self):
		return f"Carte('{c_couleur[self.couleur]}', {self.numero}, {c_trouve[self.statut]}, {self.x}, {self.y})"

#----------------------------------------
# Définition procédures
#----------------------------------------
def switch(b1):
	if b1["state"] == "normal":
		b1["state"] = "disabled"
	else:
		b1["state"] = "normal"
#----------------------------------------
def verifie_ecart():
	# on va bayer le plateau pour savoir si une carte reste à placer
	# pour cela on parcourt le jeu complet pour les cartes en statut 1
	if debug:
		print("=========================")
		print("Entrée dans verifie_ecart")
		print("=========================")
	for i in jeu:
		if i.statut ==1:
			# sinon on va regarder dans la colonne si une carte se trouve au-dessous ou au-dessus
			if ecart(i):
				if debug:
					print(i.__repr__())
				return True
	return False
#----------------------------------------
def ecart(carte):
	if debug:
		print("===================")
		print ("Entrée dans ecart")
		print("===================")
	if carte.statut != 1: # la carte n'est pas sur le plateau
		return False
	couleur = carte.couleur
	face = carte.numero # valeur faciale 1->13
	if debug:
		print (f"num {face} coul {c_couleur[couleur]} ")
		print (f"attendu à gauche {prochain_gauche[couleur]} à droite {prochain_droite[couleur]}")
	b_masque_haut= False
	b_masque_bas= False
	# On regarde à gauche et à droite pour voir si la carte peut être écartée
	if prochain_gauche[couleur] == face or prochain_droite[couleur] == face: # écart possible
		if carte.py!=0 and carte.py<max_ligne: # la carte est potentiellement masquée
			 # on va itérer sur la colonne
			if debug:
				print ("range au dessus 0 ",carte.py)
			for i in range(0,carte.py):
				if plateau[i][carte.px] and i!=carte.py: # place occupée et ce n'est pas la carte actuelle
					if debug:
						print ("Carte au-dessus colonne ",carte.px, "ligne ",i)
					b_masque_haut = True
					break # on stoppe la boucle i devenue inutile
			if debug:
				print ("range en dessous",carte.py," ",max_ligne)
			for i in range(carte.py,max_ligne+1):
				if plateau[i][carte.px] and i!=carte.py: # place occupée et ce n'est pas la carte actuelle
					if debug:
						print ("Carte au-dessous colonne ",carte.px, "ligne ",i)
					b_masque_bas = True
					break # on stoppe la boucle i devenue inutile
	else:
		return False # on s'est trompé de carte. Elle n'a de place ni à gauche ni à droite
	if b_masque_bas and b_masque_haut: # la carte ne peut être prise car masquée verticalement
		return False
	else:
		return True
#----------------------------------------
def clignote(carte):
	# on va faire disparaitre puis afficher 3 fois la carte (première pouvant être écratée)
	# On balaye le jeu pour trouver le premier écart possible
	prise_possible=False
	if debug:
	#	mb.showinfo(titre_app,"Clignote")
		print("====================")
		print("Entrée dans Clignote")
		print("====================")
	for i in jeu:
		if i.statut == 1: # sur le plateau
			if ecart(i): # possible d'écarter
				for n in range(3):
					i.place_forget()
					time.sleep(0.1)
					fen.update_idletasks()
					i.affiche()
					time.sleep(0.1)
					fen.update_idletasks()
					if debug:
						print ("flash X",n)
				prise_possible=True
				break
	if not prise_possible:
		carte.rien_ecart()
#----------------------------------------
def emplacement():
	if debug:
		print("=====================")
		print("Entrée dans placement")
		print("=====================")
	im2= PhotoImage(file="./image/doscarte.gif", master=fen).zoom(2,2)
	for i in range(max_carte): # dos des cartes sur le plateau
		for j in range(max_rangee):
			x0 = rangee+90 + i*large_carte
			y0 = haut_carte * j + 100
			liste_im.append(im2)
			# liste_etat.append(0) # emplacement vide
			canv.create_image(x0, y0 , image = liste_im[-1])
	for i in range(4): # dos des cartes sur les écart gauche et droite
		x0 = rangee/2 
		y0 = haut_carte *i + 100
		if debug:
			print (f"xg {x0} yg {y0}")
		tas_gauche.append(im2) # on ajoute les 4 dos de carte à gauche
		tas_droite.append(im2) # on ajoute les 4 à droite
		canv.create_image(x0, y0 , image = tas_gauche[-1])
		prochain_gauche[i] = 1 # on attend donc un as
		x0 = carre_dim_fen - rangee/2
		if debug:
			print (f"xd {x0} yd {y0}")
		canv.create_image(x0, y0 , image = tas_droite[-1])
		prochain_droite[i] = 13 # on attend donc un roi (13))
#----------------------------------------
def remplir():
	if debug:
		print("===================")
		print("Entrée dans remplir")
		print("===================")
	global max_ligne
	global inc_reste
	global plateau
	global reste_compteur_l
	prise_possible = False
	# On va balayer toutes les positions libres du plateau
	# tant que aucune carte ne peut être écartée
	# et que le nombre max de ligne n'est pas atteint
	while (max_ligne < max_rangee) and (prise_possible == False):
		for j in range(max_ligne+1): # On passe en revue chaque ligne jusqu'à la dernière ligne distribuée
			for i in range(max_carte): # on vérifie les 10 positions possibles sur une ligne
				#if debug:
				#	mb.showinfo(titre_app,f"rangée {j} colonne {i} Position occupée {plateau[j][i]}")
				fen.update_idletasks()
				if not plateau[j][i]: # place libre
					for c in jeu: # on en revue le tas pour placer la première carte possible
						if c.statut == 0: # On a trouvé une carte dispo
							time.sleep(0.1) # pour ralentir la distribution de nouvelles cartes
							if debug:
								print(" statut ",c.statut, " couleur ",c.couleur," num ",c.numero)
							plateau[j][i] = True # la place est occupée
							c.position(i,j) # on enregistre la position dans le plateau pour pouvoir le libérer
							c.statut = 1 # le statut passe de "tas" à "posée sur le plateau"
							inc_reste -= 1 # on met à jour le nombre de cartes restantes à poser
							x0 = rangee+20 + i * large_carte
							y0 = haut_carte * (j+1) -80
							c.x=x0
							c.y=y0
							c.affiche()
							if debug:
								print ("Ligne ",j," Colonne ",i, "Reste ",inc_reste," carte ",c.__repr__())
							break # carte positionnée on sort de la boucle for c
						# end if
					# end for c
				# end if
			# end for i
		# end for j
		if verifie_ecart(): # On a tout rempli on vérifie qu'au moins une carte est prenable
			if debug:
				print("Ecart Oui")
			prise_possible = True
			btn_melange["state"]= "disabled" # on grise le bouton distribuer si pas déjà grisé
			break # On stoppe le while
		if not prise_possible and max_ligne < max_rangee: # On a atteint la dernière positition sur la ligne
		# sans pouvoir placer une carte prenable : on incrémente de un la ligne max
			max_ligne += 1 # on augmente la limite. Cela servira à la prochaine distribution
	# end while
	# il faudra échanger
	reste_plateau=compte()
	texte = f"Reste {inc_reste}/{len(jeu)} plateau {reste_plateau}"
	#reste_compteur_l est l'id du label créé
	reste_compteur_l.config(text=texte)
	#canv.itemconfigure(reste_compteur, text=texte)

	return prise_possible # permet de savoir s'il reste des cartes à placer
#----------------------------------------
def compte():
	if debug:
		print("==================")
		print("Entrée dans compte")
		print("==================")
	reste_plateau = 0
	for x in range(max_ligne):
		for y in range(max_carte):
			if plateau[x][y]: # place occupée
				reste_plateau +=1
	#lib_reste_compteur.config(text=f"Reste {inc_reste}/{len(jeu)} plateau {reste_plateau}") # on affiche() le résultat
	#reste_compteur_i.configure(fen, text="lib_reste_compteur")
	return reste_plateau
#----------------------------------------
def melange():
	if debug:
		print("===================")
		print("Entrée dans mélange")
		print("===================")
	switch(btn_melange)
	for e in range(len(jeu)):
		x = random.randrange(0,len(jeu))
		jeu[x],jeu[e] = jeu[e],jeu[x]
	#if debug:
	#	for c in range(4):
	#		texteLabel = Label(fen, text = jeu[nb_carte*c:nb_carte+nb_carte*c])
	#		texteLabel.pack()
	btn_melange['text']="Distribuer" # On change le texte du bouton d'action
	# On commence par afficher les emplacement avec dos de carte
	emplacement()
	# Puis on rempli ligne par ligne en comblant les trous
	# Tant qu'aucune carte n'est jouable
	remplir()
	# il faudra vérifier qu'on peut échanger
	#btn_melange["state"] = "disabled"
#----------------------------------------
def entoure(carte, b_tour=True):
	sommets=(carte.x-2,carte.y-116,carte.x+large_carte-9,carte.y+haut_carte-122)
	if debug:
		print ("Sommets ",sommets)
	if b_tour:
		tracer = "orange"
	else:
		tracer = "green"
	canv.create_rectangle(sommets, width=epaisseur, outline=tracer)


#----------------------------------------
# corp du sujet avant loop
#----------------------------------------
#----------------------------------------
fen = MyWindow(titre_app, f"{carre_dim_fen}x{carre_dim_fen}")

racine="./image/"
iconfile="buttonserve2.png"
app_icone = tk.PhotoImage(file=racine+iconfile,master=fen)
fen.iconphoto(True,app_icone)
canv=Canvas(fen,width=carre_dim_fen,height=carre_dim_fen,background='green')
#----------------------------------------
# init var globales
#----------------------------------------
def nouvelle_partie():
	if debug:
		print("="*30)
		print("Entrée dans nouvelle_partie()")
		print("="*30)
	global reste_compteur_l
	plateau=[False] * max_rangee # On va générer un tableau à 2 dim rempli de False
	for i in range((max_rangee)): # chaque position est vide, elle passe à True si remplie
		plateau[i] = [False] * max_carte
	liste_im=[]
#liste_etat=[]
	tas_gauche=[] # liste des images du tas gauche
	tas_droite=[] # lsite des images du tas droite
	prochain_gauche=[0] *4
	prochain_droite=[0] *4
	jeu=[] # construction du tas il contient l'ensemble des cartes avec leur statut
	if debug:
		print (c_couleur)
		print (c_trouve)
	for nj in range(0,2): # deux jeux de 52 cartes
		for c in range(4):
			for d in range(nb_carte):
				fichier_image = "./image/"+f"c{c+1}_{d+1}.gif" # nom du fichier gif contenant l'image du bouton
				im = PhotoImage(file=fichier_image, master=fen).zoom(2,2)
				jeu.append(Carte(num=d+1, coul=c, master=fen,image=im))
			#if debug:
			#	texte = jeu[nb_carte*c:nb_carte+nb_carte*c]
			#	print (texte)
			#	texteLabel = Label(fen, text = texte)
			#	texteLabel.pack()
	inc_reste = len(jeu)
	reste_compteur=compte()
	lib_reste_compteur = f"Reste {inc_reste}/{len(jeu)} plateau {reste_plateau}" # on affiche() le résultat
	if debug:
		print(lib_reste_compteur)
	reste_compteur_l = tk.Label(fen, text=lib_reste_compteur, bg="green", fg="white")
	reste_compteur_l.place(x=carre_dim_fen/2+140, y=carre_dim_fen-250)
#----------------------------------------
#----------------------------------------
# On dessine les deux lignes verticales qui sépare le plateau des écarts gauche et droite
#----------------------------------------
ligne1 = canv.create_line(rangee,10,rangee,carre_dim_fen-10,width=4,fill='#d05e82')
# 							X0,y0,X1,y1
ligne2 = canv.create_line(carre_dim_fen-rangee,10,carre_dim_fen-rangee,carre_dim_fen-10,width=4,fill='#d05e82')
canv.pack()
#----------------------------------------

nouvelle_partie()
btn_melange=Button(fen, text="Mélanger",command=remplir)
btn_melange.pack()
btn_quit=Button(fen, text="Quitter", command=fen.destroy)
btn_quit.pack()

im = PhotoImage(file="./image/buttonserve2.gif",master=fen).zoom(2,2)
button = Button(fen, image = im, command = clignote)
button.place(x=carre_dim_fen/2, y=carre_dim_fen - 250)
fen.resizable(width=False, height=False)
#----------------------------------------
# loop événementielle
#----------------------------------------
melange()
fen.mainloop()
