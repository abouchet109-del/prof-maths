# Topologie : corrigés rédigés par Claude

Pas de corrigé officiel pour ces exercices : solutions **vérifiées par Claude, à confirmer**. Elles n’utilisent que le poly de Paris Cité (chapitres 1 et 2) et l’analyse réelle de L1-L2 ; toute exception est signalée. La raison de chaque étape est entre parenthèses. « Second triangle » désigne la seconde inégalité triangulaire : $|d(x,y)-d(y,z)|\le d(x,z)$.

## topo-td1-ex01

**Idée clé.** Être une partie de $A\cap B$, c'est être une partie de $A$ et une partie de $B$. Pour la réunion, un seul sens marche.

**1.** Il y a égalité. Pour toute partie $C$ de $X$ :
$$C\in\mathcal P(A\cap B)\iff C\subset A\cap B\iff(C\subset A\text{ et }C\subset B)\iff C\in\mathcal P(A)\cap\mathcal P(B)$$
(définitions de $\mathcal P$ et de l'intersection).

**2.** On a toujours $\mathcal P(A)\cup\mathcal P(B)\subset\mathcal P(A\cup B)$ : si $C\subset A$ ou $C\subset B$, alors $C\subset A\cup B$.

L'inclusion réciproque est fausse en général : pour $X=\{1,2\}$, $A=\{1\}$ et $B=\{2\}$, la partie $\{1,2\}$ est dans $\mathcal P(A\cup B)$, mais ni dans $\mathcal P(A)$ ni dans $\mathcal P(B)$.

**Précision : il y a égalité si et seulement si $A\subset B$ ou $B\subset A$.**

- Si $A\subset B$, alors $A\cup B=B$, donc $\mathcal P(A\cup B)=\mathcal P(B)\subset\mathcal P(A)\cup\mathcal P(B)$. Même chose si $B\subset A$.
- S'il y a égalité, alors $A\cup B\in\mathcal P(A\cup B)=\mathcal P(A)\cup\mathcal P(B)$. Donc $A\cup B\subset A$, d'où $B\subset A$, ou bien $A\cup B\subset B$, d'où $A\subset B$.

**Piège.** « Comparer » demande l'inclusion vraie et un contre-exemple pour l'autre.

## topo-td1-ex02

**Idée clé.** Une telle topologie s'écrit $\{\emptyset,X,U,V\}$. Tout se joue sur $U\cap V$ et $U\cup V$.

**Forme générale.** Une topologie contient $\emptyset$ et $X$ (définition). Avec 4 éléments, $\tau=\{\emptyset,X,U,V\}$, où $U\ne V$ sont deux parties différentes de $\emptyset$ et de $X$. Elle doit contenir $U\cap V$ et $U\cup V$ (stabilité par intersection finie et par union).

**Cas 1 : l'une est incluse dans l'autre,** par exemple $U\subsetneq V$. Alors $U\cap V=U$ et $U\cup V=V$ sont dans $\tau$, donc $\tau$ est bien une topologie. Comme $U\ne\emptyset$ et $V\ne X$, $U$ a un élément et $V$ en a deux. Il y a 3 choix pour $U=\{a\}$, puis 2 choix pour $V=\{a,b\}$, soit **6 topologies**.

**Cas 2 : aucune n'est incluse dans l'autre.** Alors $U\cap V$ est différent de $U$, de $V$ et de $X$, donc $U\cap V=\emptyset$. De même $U\cup V$ est différent de $U$, de $V$ et de $\emptyset$, donc $U\cup V=X$. Ainsi $V=U^c$. Réciproquement, $\{\emptyset,X,U,U^c\}$ est une topologie. L'une des deux parties est un singleton, soit **3 topologies**.

**Réponse : 9 topologies.**

- $\{\emptyset,X,\{1\},\{1,2\}\}$, $\{\emptyset,X,\{1\},\{1,3\}\}$, $\{\emptyset,X,\{2\},\{1,2\}\}$
- $\{\emptyset,X,\{2\},\{2,3\}\}$, $\{\emptyset,X,\{3\},\{1,3\}\}$, $\{\emptyset,X,\{3\},\{2,3\}\}$
- $\{\emptyset,X,\{1\},\{2,3\}\}$, $\{\emptyset,X,\{2\},\{1,3\}\}$, $\{\emptyset,X,\{3\},\{1,2\}\}$

**Piège.** $\{\emptyset,X,\{1\},\{2\}\}$ n'en est pas une : il manque $\{1\}\cup\{2\}$.

## topo-td1-ex03

**Idée clé.** On enlève les valeurs absolues par cas. Pour $p=+\infty$, on se recentre au milieu $\left(\frac32,1\right)$ de $[a,b]$.

**Cas $p=2$.** On compare les carrés, car les distances sont positives :
$$(x_1-1)^2+x_2^2=(x_1-2)^2+(x_2-2)^2\iff 2x_1+4x_2=7.$$
C'est la droite $2x_1+4x_2=7$, médiatrice usuelle de $[a,b]$.

**Cas $p=1$.** L'équation $|x_1-1|+|x_2|=|x_1-2|+|x_2-2|$ s'écrit $\varphi(x_1)=\psi(x_2)$ avec $\varphi(s)=|s-1|-|s-2|$ et $\psi(s)=|s-2|-|s|$. En enlevant les valeurs absolues :

- $\varphi(s)=-1$ si $s\le1$, $\ 2s-3$ si $1\le s\le2$, $\ 1$ si $s\ge2$ ;
- $\psi(s)=2$ si $s\le0$, $\ 2-2s$ si $0\le s\le2$, $\ -2$ si $s\ge2$.

Comme $\varphi$ est à valeurs dans $[-1,1]$, l'égalité impose $x_2\in[0,2]$ et $2-2x_2=\varphi(x_1)$, c'est-à-dire $x_2=1-\frac12\varphi(x_1)$. L'ensemble est la réunion de :

- la demi-droite $x_1\le1$, $x_2=\frac32$ ;
- le segment $1\le x_1\le2$, $x_2=\frac52-x_1$ ;
- la demi-droite $x_1\ge2$, $x_2=\frac12$.

**Cas $p=+\infty$.** On pose $u=x_1-\frac32$ et $v=x_2-1$. L'équation devient
$$\underbrace{\max\left(\left|u+\tfrac12\right|,|v+1|\right)}_{G}=\underbrace{\max\left(\left|u-\tfrac12\right|,|v-1|\right)}_{D}.$$
Changer $(u,v)$ en $(-u,-v)$ échange $G$ et $D$ : l'ensemble est symétrique par rapport à $(0,0)$. Il suffit donc de traiter $v\ge0$.

- **$v=0$.** Par symétrie, on prend $u\ge0$. Alors $G=\max(u+\frac12,1)$ et $D=\max(|u-\frac12|,1)$. Si $u\le\frac12$, $G=D=1$ : solution. Si $u>\frac12$, $G=u+\frac12$ est strictement plus grand que $1$ et que $|u-\frac12|$, donc $G>D$. Il reste $|u|\le\frac12$.
- **$v>0$ et $u\ge0$.** On a $v+1>1$ et $v+1>|v-1|$. Si $u=0$, $G=v+1$ et $D=\max(\frac12,|v-1|)<G$. Si $u>0$, on a aussi $u+\frac12>|u-\frac12|$, donc $G>D$. Aucune solution.
- **$v>0$ et $u<0$.** On pose $w=-u>0$ : $G=\max(|w-\frac12|,v+1)$ et $D=\max(w+\frac12,|v-1|)$, avec $|w-\frac12|<w+\frac12$ et $|v-1|<v+1$. Si $v+1>w+\frac12$, alors $G>D$. Si $v+1<w+\frac12$, alors $D>G$. Si $v+1=w+\frac12$, alors $G=D$. Les solutions sont donc $u=-v-\frac12$.

Par symétrie, pour $v<0$ les solutions sont $u=-v+\frac12$. En revenant à $x$, l'ensemble est la réunion de :

- la demi-droite $x_1+x_2=2$, $x_1\le1$ ;
- le segment $1\le x_1\le2$, $x_2=1$ ;
- la demi-droite $x_1+x_2=3$, $x_1\ge2$.

**Piège.** Pour $p=1$ et $p=+\infty$, ce n'est pas une droite. Contrôle : pour $p=+\infty$, $(0,2)$ est à distance $2$ de $a$ et de $b$.

## topo-td1-ex10

**Idée clé.** Une borne inférieure sur un ensemble plus grand est plus petite. L'adhérence ne la change pas, car on approche chaque point adhérent à $\varepsilon$ près.

On suppose $A$ et $B$ non vides.

**1. $d(\bar A,\bar B)=d(A,B)$.**

- **$\le$ :** $A\times B\subset\bar A\times\bar B$, donc la borne inférieure sur $\bar A\times\bar B$ est inférieure ou égale à celle sur $A\times B$.
- **$\ge$ :** soient $x\in\bar A$, $y\in\bar B$ et $\varepsilon>0$. Il existe $a\in A$ et $b\in B$ avec $d(x,a)<\varepsilon$ et $d(y,b)<\varepsilon$ (définition d'un point adhérent). Alors
$$d(A,B)\le d(a,b)\le d(a,x)+d(x,y)+d(y,b)\le d(x,y)+2\varepsilon$$
(inégalité triangulaire). On fait tendre $\varepsilon$ vers $0$ : $d(A,B)\le d(x,y)$. On prend la borne inférieure sur $x\in\bar A$ et $y\in\bar B$ : $d(A,B)\le d(\bar A,\bar B)$.

**2. $d(\mathring A,\mathring B)\ge d(A,B)$,** si $\mathring A$ et $\mathring B$ sont non vides, car $\mathring A\times\mathring B\subset A\times B$. (Si l'un des deux est vide, la distance n'est pas définie, ou vaut $+\infty$ par convention.)

L'inégalité peut être stricte. Dans $\mathbb R$, soient $A=\{0\}\cup\,]2,3[$ et $B=\,]-1,0[$. Alors $d(A,B)=0$, car $-\frac1n\in B$ tend vers $0\in A$. Mais $\mathring A=\,]2,3[$ et $\mathring B=B$, donc $d(\mathring A,\mathring B)=2$.

**Piège.** L'intérieur peut faire disparaître les points qui réalisent la distance ; l'adhérence n'en ajoute que des limites.

## topo-td1-ex11

**Idée clé.** On met ensemble un trou, un point isolé et des rationnels : chacun sépare deux des cinq ensembles.

On prend
$$A=\,]0,1[\,\cup\,]1,2[\,\cup\,\{3\}\,\cup\,(\mathbb Q\cap[4,5]).$$

- **$\mathring A=\,]0,1[\,\cup\,]1,2[$.** Cette partie est un ouvert inclus dans $A$. Aucun autre point de $A$ n'est intérieur : un intervalle ouvert centré en $3$, ou en un point de $\mathbb Q\cap[4,5]$, contient des irrationnels proches qui ne sont pas dans $A$ ($\mathbb Q^c$ est dense dans $\mathbb R$).
- **$\overline A=[0,2]\cup\{3\}\cup[4,5]$.** L'adhérence d'une réunion finie est la réunion des adhérences, et $\overline{\mathbb Q\cap[4,5]}=[4,5]$ par densité de $\mathbb Q$.
- **$\mathring{\overline A}=\,]0,2[\,\cup\,]4,5[$** (le point $3$ est isolé, les extrémités ne sont pas intérieures).
- **$\overline{\mathring A}=[0,2]$** (adhérence d'une réunion finie).

Ils sont tous distincts. Le tableau donne l'appartenance de cinq points :

| | $0$ | $1$ | $3$ | $4{,}5$ | $\sqrt{17}$ |
|---|---|---|---|---|---|
| $A$ | non | non | oui | oui | non |
| $\mathring A$ | non | non | non | non | non |
| $\overline A$ | oui | oui | oui | oui | oui |
| $\mathring{\overline A}$ | non | oui | non | oui | oui |
| $\overline{\mathring A}$ | oui | oui | non | non | non |

Les cinq lignes sont deux à deux différentes ($\sqrt{17}\approx4{,}12$ est irrationnel).

**Piège.** Il faut calculer les cinq ensembles et justifier qu'ils sont distincts, pas seulement donner $A$.

## topo-td1-ex12

**Idée clé.** $\mathring B$ est un voisinage de chacun de ses points, et un point adhérent à $A$ a des points de $A$ dans tous ses voisinages.

**1.** Soit $x\in\bar A\cap\mathring B$. L'ensemble $\mathring B$ est un ouvert qui contient $x$, donc un voisinage de $x$. Comme $x\in\bar A$, ce voisinage rencontre $A$ : $\mathring B\cap A\ne\emptyset$ (définition d'un point adhérent). Or $\mathring B\subset B$, donc $A\cap B\ne\emptyset$.

**2.** Non. Dans $\mathbb R$, soient $A=B=\{0\}$. Alors $A\cap B=\{0\}\ne\emptyset$, mais $\mathring B=\emptyset$, donc $\bar A\cap\mathring B=\emptyset$.

**3.** On a $A\subset A\cup B$, donc $\bar A\subset\overline{A\cup B}=A\cup B$ (croissance de l'adhérence, puis $A\cup B$ fermé). Or $\bar A\cap B=\emptyset$ (hypothèse), donc $\bar A\subset A$. Comme $A\subset\bar A$ toujours, $A=\bar A$ : $A$ est fermé.

**Piège.** Dans la question 1, c'est $\mathring B$ qui sert de voisinage, pas $B$.

## topo-td2-ex01

**Idée clé.** La distance $D$ majore chaque distance de coordonnée : $d(x_1,y_1)\le D$ et $d(x_2,y_2)\le D$.

**1.** Soit $((a_n,b_n))_n$ une suite de $A\times B$ qui converge vers $(x,y)\in X^2$ pour $D$. Alors
$$0\le d(a_n,x)\le D((a_n,b_n),(x,y))\to0,$$
donc $a_n\to x$. Comme $A$ est fermé, $x\in A$ (caractérisation séquentielle des fermés). De même $b_n\to y$ et $y\in B$. Donc $(x,y)\in A\times B$, et $A\times B$ est fermé (même caractérisation).

**2.** Soit $(a,b)\in A\times B$ (si $A\times B=\emptyset$, il est ouvert). Comme $A$ et $B$ sont ouverts, il existe $r_1,r_2>0$ avec $B(a,r_1)\subset A$ et $B(b,r_2)\subset B$. On pose $r=\min(r_1,r_2)>0$. Si $D((x,y),(a,b))<r$, alors $d(x,a)<r\le r_1$ et $d(y,b)<r\le r_2$, donc $x\in A$ et $y\in B$. Ainsi $B_D((a,b),r)\subset A\times B$, et $A\times B$ est ouvert.

**Piège.** Dans $B(b,r_2)\subset B$, la première lettre $B$ est une boule, la seconde la partie : à l'écrit, nommer la boule autrement évite la confusion.

## topo-td2-ex03

**Idée clé.** L'inégalité triangulaire coince $d(l_1,l_2)$ entre $0$ et une quantité qui tend vers $0$.

**1.** Pour tout $n$ :
$$0\le d(l_1,l_2)\le d(l_1,x_n)+d(x_n,l_2)$$
(inégalité triangulaire). Le membre de droite tend vers $0$, car $x_n\to l_1$ et $x_n\to l_2$. Donc $d(l_1,l_2)=0$, d'où $l_1=l_2$ (axiome de séparation d'une distance).

**2.** Non. Soit $X$ un ensemble à au moins deux points, muni de la topologie grossière $\{\emptyset,X\}$. Le seul voisinage d'un point $x$ est $X$. Pour toute suite $(x_n)$ et tout $x\in X$, on a $x_n\in X$ pour tout $n$, donc $x_n\to x$ : toute suite converge vers tous les points.

**Remarque.** L'unicité reste vraie dans un espace topologique **séparé** : si $l_1\ne l_2$, on prend des ouverts disjoints $U\ni l_1$ et $V\ni l_2$. À partir d'un certain rang, $x_n$ serait dans $U\cap V=\emptyset$.

**Piège.** Pour la question 2, vérifier la définition de la convergence avec les voisinages, pas avec une distance.

## topo-td2-ex04

**Idée clé.** Pour aller d'un voisinage de $a$ à un voisinage de $b$ avec des pas très petits, la suite doit passer tout près de chaque $c$ situé entre les deux.

Soit $V\subset\mathbb R$ l'ensemble des valeurs d'adhérence. Il faut montrer : si $a<b$ sont dans $V$ et $a<c<b$, alors $c\in V$. En effet, les parties de $\mathbb R$ qui ont cette propriété sont exactement les intervalles ; $\emptyset$ et les singletons en sont.

Soient $\varepsilon>0$ et $N\in\mathbb N$. On cherche $n\ge N$ avec $|u_n-c|<\varepsilon$.

1. Il existe $N_1\ge N$ tel que $|u_{n+1}-u_n|<\varepsilon$ pour tout $n\ge N_1$ (hypothèse $u_{n+1}-u_n\to0$).
2. Il existe $p\ge N_1$ avec $|u_p-a|<c-a$, donc $u_p<c$ ($a$ est valeur d'adhérence et $c-a>0$).
3. Il existe $q>p$ avec $|u_q-b|<b-c$, donc $u_q>c$ ($b$ est valeur d'adhérence et $b-c>0$).
4. Soit $n$ le plus petit entier strictement supérieur à $p$ tel que $u_n\ge c$. Il existe, car $q$ convient. Alors $u_{n-1}<c$ : si $n-1=p$, c'est l'étape 2 ; sinon, c'est la minimalité de $n$.
5. Comme $n-1\ge p\ge N_1$ : $c\le u_n=u_{n-1}+(u_n-u_{n-1})<c+\varepsilon$ (étapes 4 et 1).

Donc $n\ge N$ et $|u_n-c|<\varepsilon$. Ainsi $c$ est valeur d'adhérence, et $V$ est un intervalle.

**Piège.** Choisir $N_1$ **avant** $p$ et $q$ : sinon, les pas entre $p$ et $q$ ne sont pas contrôlés.

## topo-td2-ex08

**Idée clé.** Dans un espace discret, un point assez proche de $x$ est égal à $x$.

Soient $x\in X$ et $\varepsilon>0$. L'espace est muni de la distance discrète : $d(x,x')=1$ si $x\ne x'$, et $0$ sinon. On prend $\alpha=1$. Si $d(x,x')<1$, alors $x'=x$, donc $\delta(f(x),f(x'))=0<\varepsilon$. Donc $f$ est continue en $x$ (définition $\varepsilon$-$\alpha$), pour tout $x\in X$.

**Autre méthode.** Toute partie de $X$ est ouverte. L'image réciproque par $f$ de tout ouvert de $Y$ est donc ouverte, et $f$ est continue.

**Remarque.** Si « discret » signifie seulement que chaque singleton est ouvert, il existe $r_x>0$ avec $B(x,r_x)=\{x\}$. La même preuve marche avec $\alpha=r_x$.

**Piège.** Avec la distance discrète, $\alpha=1$ marche pour tous les points : $f$ est même uniformément continue.

## topo-td2-ex09

**Idée clé.** On écrit $y=f(x)$, on approche $x$ par des points de $A$, et la continuité transporte la convergence.

Soit $y\in Y$. Il faut montrer que $y\in\overline{f(A)}$.

1. Il existe $x\in X$ avec $y=f(x)$ ($f$ surjective).
2. Il existe une suite $(a_n)$ de $A$ avec $a_n\to x$ ($\bar A=X$ et caractérisation séquentielle de l'adhérence).
3. $f(a_n)\to f(x)=y$ ($f$ continue).
4. La suite $(f(a_n))$ est dans $f(A)$ et converge vers $y$, donc $y\in\overline{f(A)}$.

Donc $\overline{f(A)}=Y$ : $f(A)$ est dense dans $Y$.

**Autre méthode.** $Y=f(X)=f(\bar A)\subset\overline{f(A)}$ (caractérisation de la continuité par les adhérences).

**Piège.** Sans la surjectivité, on obtient seulement que $f(A)$ est dense dans $f(X)$.

## topo-td2-ex10

**Idée clé.** Pour des ouverts, la continuité est locale. Pour des fermés, on passe par l'image réciproque d'un fermé, et il faut une réunion **finie**.

**(i) Les $A_i$ sont ouverts.** Soient $x\in X$ et $\varepsilon>0$. Il existe $i$ avec $x\in A_i$ (recouvrement).

- Il existe $\alpha_1>0$ tel que, pour $x'\in A_i$ : $d(x,x')<\alpha_1\Rightarrow\delta(f(x),f(x'))<\varepsilon$ ($f_{|A_i}$ continue en $x$).
- Il existe $r>0$ avec $B(x,r)\subset A_i$ ($A_i$ ouvert).

On pose $\alpha=\min(\alpha_1,r)$. Si $d(x,x')<\alpha$, alors $x'\in A_i$ et $d(x,x')<\alpha_1$, donc $\delta(f(x),f(x'))<\varepsilon$. Ainsi $f$ est continue en $x$.

**(ii) Les $A_i$ sont fermés et $I$ est fini.** Soit $F$ un fermé de $Y$. Comme $X=\bigcup_iA_i$ :
$$f^{-1}(F)=\bigcup_{i\in I}\left(f^{-1}(F)\cap A_i\right)=\bigcup_{i\in I}(f_{|A_i})^{-1}(F).$$
Pour chaque $i$, $(f_{|A_i})^{-1}(F)$ est un fermé de $A_i$ ($f_{|A_i}$ continue). Il s'écrit donc $B_i\cap A_i$ avec $B_i$ fermé de $X$ (fermés d'un sous-espace). C'est une intersection de deux fermés de $X$, donc un fermé de $X$. Une réunion **finie** de fermés est fermée : $f^{-1}(F)$ est fermé, et $f$ est continue.

**Contre-exemple avec $I$ infini.** Soient $X=Y=\mathbb R$ et $A_x=\{x\}$ pour $x\in\mathbb R$. Ce sont des fermés dont la réunion est $\mathbb R$. Soit $f$ définie par $f(0)=1$ et $f(x)=0$ si $x\ne0$. Chaque restriction $f_{|\{x\}}$ est continue (espace réduit à un point), mais $f$ n'est pas continue en $0$ : $\frac1n\to0$ et $f\left(\frac1n\right)=0\not\to1=f(0)$.

**Piège.** Dans (ii), un fermé de $A_i$ n'est un fermé de $X$ que parce que $A_i$ est fermé dans $X$.

## topo-td3-ex01

**Idée clé.** Les deux sont complets. Pour la réunion, l'une des deux parties contient une infinité de termes de la suite.

**$A\cap B$ est complet.** Soit $(u_n)$ une suite de Cauchy de $A\cap B$. C'est une suite de Cauchy de $A$, complet, donc elle converge vers un $a\in A$. De même, elle converge vers un $b\in B$. Par unicité de la limite dans $X$, $a=b\in A\cap B$. (Si $A\cap B=\emptyset$, il n'y a rien à vérifier.)

**$A\cup B$ est complet.** Soit $(u_n)$ une suite de Cauchy de $A\cup B$.

1. L'un des ensembles $\{n:u_n\in A\}$ et $\{n:u_n\in B\}$ est infini, car leur réunion est $\mathbb N$. Disons que c'est le premier.
2. On en tire une suite extraite $(u_{\varphi(n)})$ à valeurs dans $A$. Elle est de Cauchy, car $\varphi(n)\ge n$, donc elle converge vers un $a\in A$ ($A$ complet).
3. Donc $a$ est une valeur d'adhérence de la suite de Cauchy $(u_n)$, et $u_n\to a$ (une suite de Cauchy qui a une valeur d'adhérence converge vers elle).

Comme $a\in A\cup B$, $A\cup B$ est complet.

**Piège.** Une réunion **infinie** de parties complètes peut ne pas être complète : $\mathbb Q=\bigcup_{q\in\mathbb Q}\{q\}$.

## topo-td3-ex02

**Idée clé.** $\delta(m,n)=\left|\frac1m-\frac1n\right|$. Pour les deux distances, chaque singleton est une boule.

**1.** $d$ est la restriction à $\mathbb N^*$ de la distance usuelle de $\mathbb R$ : c'est une distance (distance induite). Pour $\delta$ :
$$\delta(m,n)=\frac{|m-n|}{mn}=\left|\frac1m-\frac1n\right|.$$

- $\delta\ge0$ et $\delta(m,n)=\delta(n,m)$.
- $\delta(m,n)=0\iff\frac1m=\frac1n\iff m=n$.
- $\left|\frac1m-\frac1n\right|\le\left|\frac1m-\frac1k\right|+\left|\frac1k-\frac1n\right|$ (inégalité triangulaire dans $\mathbb R$).

**2.** On montre que les deux distances définissent la même topologie, celle où toute partie est ouverte.

- **Pour $d$ :** si $n\ne m$, $d(m,n)\ge1$. Donc $B_d(m,1)=\{m\}$.
- **Pour $\delta$ :** soit $n\ne m$. Si $n\ge m+1$, $\delta(m,n)=\frac1m-\frac1n\ge\frac1m-\frac1{m+1}=\frac1{m(m+1)}$. Si $n\le m-1$, $\delta(m,n)=\frac1n-\frac1m\ge\frac1{m-1}-\frac1m=\frac1{m(m-1)}>\frac1{m(m+1)}$. Donc $B_\delta\left(m,\frac1{m(m+1)}\right)=\{m\}$.

Dans les deux cas, les singletons sont ouverts, donc toute partie l'est (réunion d'ouverts). Les deux topologies sont égales, donc $d$ et $\delta$ sont topologiquement équivalentes (deux distances le sont si et seulement si elles définissent la même topologie).

**3.**

- **Pour $d$ : non.** $d(n,n+1)=1$ pour tout $n$ : la définition échoue pour $\varepsilon=1$.
- **Pour $\delta$ : oui.** Si $p,q\ge N$, alors $\frac1p$ et $\frac1q$ sont dans $\left]0,\frac1N\right]$, donc $\delta(p,q)\le\frac1N$, qui est aussi petit qu'on veut.

**4.**

- **$(\mathbb N^*,d)$ est complet.** Soit $(u_n)$ de Cauchy. Avec $\varepsilon=1$, il existe $N$ tel que $d(u_p,u_q)<1$, donc $u_p=u_q$, pour tous $p,q\ge N$. La suite est constante à partir du rang $N$, donc elle converge.
- **$(\mathbb N^*,\delta)$ n'est pas complet.** La suite $(n)$ est de Cauchy. Si elle convergeait vers un $m\in\mathbb N^*$, on aurait $\delta(n,m)=\left|\frac1n-\frac1m\right|\to0$. Or cette quantité tend vers $\frac1m\ne0$.

**Piège.** Deux distances topologiquement équivalentes n'ont ni les mêmes suites de Cauchy ni la même complétude.

## topo-td3-ex03

**Idée clé.** L'uniforme continuité envoie les suites de Cauchy sur des suites de Cauchy. La continuité de $f^{-1}$ ramène la limite.

**1.** On suppose $Y$ complet. Soit $(x_n)$ une suite de Cauchy de $X$.

- **$(f(x_n))$ est de Cauchy.** Soit $\varepsilon>0$. Il existe $\alpha>0$ tel que $d(x,x')<\alpha\Rightarrow\delta(f(x),f(x'))<\varepsilon$ pour tous $x,x'$ ($f$ uniformément continue). Il existe $N$ tel que $d(x_p,x_q)<\alpha$ pour $p,q\ge N$ ($(x_n)$ de Cauchy). Donc $\delta(f(x_p),f(x_q))<\varepsilon$ pour $p,q\ge N$.
- **Elle converge** vers un $y\in Y$ ($Y$ complet).
- **On revient dans $X$ :** $x_n=f^{-1}(f(x_n))\to f^{-1}(y)$ ($f^{-1}$ continue, car $f$ est un homéomorphisme).

Donc $(x_n)$ converge : $X$ est complet.

**2.** Non. On prend $X=(\mathbb N^*,d)$ et $Y=(\mathbb N^*,\delta)$ de l'exercice 2 du TD3, et $f=\mathrm{id}$.

- $f$ est un homéomorphisme ($d$ et $\delta$ sont topologiquement équivalentes).
- $f$ est uniformément continue : $\delta(m,n)=\frac{|m-n|}{mn}\le d(m,n)$, donc $f$ est 1-lipschitzienne.
- $X$ est complet, mais $Y$ ne l'est pas.

**Autre contre-exemple.** $\arctan:\mathbb R\to\left]-\frac\pi2,\frac\pi2\right[$ est un homéomorphisme 1-lipschitzien. $\mathbb R$ est complet, mais pas $\left]-\frac\pi2,\frac\pi2\right[$, qui n'est pas fermé dans $\mathbb R$.

**Piège.** La continuité simple de $f$ ne suffit pas à conserver les suites de Cauchy.

## topo-td3-ex04

**Idée clé.** L'intersection est un seul point $a$, et des points $x_n\in F_n$ tendent forcément vers $a$.

**Cas où un $F_n$ est vide.** Alors les deux membres sont vides : l'égalité est vraie. On suppose maintenant tous les $F_n$ non vides.

**L'intersection.** $X$ est complet ✓, les $F_n$ sont fermés ✓, non vides ✓, décroissants ✓, de diamètre tendant vers $0$ ✓. Donc $\bigcap_nF_n=\{a\}$ (caractérisation de la complétude par les fermés emboîtés), et $f\left(\bigcap_nF_n\right)=\{f(a)\}$.

**Inclusion $\subset$.** Pour tout $n$, $a\in F_n$, donc $f(a)\in f(F_n)$. Ainsi $f(a)\in\bigcap_nf(F_n)$.

**Inclusion $\supset$.** Soit $y\in\bigcap_nf(F_n)$.

1. Pour tout $n$, il existe $x_n\in F_n$ avec $f(x_n)=y$.
2. $x_n$ et $a$ sont dans $F_n$, donc $d(x_n,a)\le\operatorname{diam}(F_n)\to0$, et $x_n\to a$.
3. $f(x_n)\to f(a)$ ($f$ continue). Or $f(x_n)=y$ pour tout $n$, donc $y=f(a)$ (unicité de la limite).

D'où l'égalité.

**Piège.** Dans l'inclusion $\supset$, le point $x_n$ dépend de $n$ : on ne peut pas prendre le même antécédent pour tous les $F_n$.

## topo-td3-ex05

**Idée clé.** Deux points distincts sont à distance plus grande que $1$ : les suites de Cauchy sont constantes à partir d'un certain rang. Décaler les indices diminue les distances.

Les $x_n$ sont supposés deux à deux distincts (sinon $d$ ne serait pas bien définie).

**1. $d$ est une distance.**

- $d\ge0$ et $d$ est symétrique (formule).
- $d(x_m,x_n)=0\iff m=n$, car $d(x_m,x_n)>1$ si $m\ne n$.
- **Inégalité triangulaire** $d(x_m,x_n)\le d(x_m,x_p)+d(x_p,x_n)$. Si $m=n$, le membre de gauche est nul. Si $m\ne n$ et $p\in\{m,n\}$, il y a égalité. Si $m,n,p$ sont deux à deux distincts, le membre de droite vaut $2+\frac1m+\frac1n+\frac2p\ge1+\frac1m+\frac1n$.

**$(X,d)$ est complet.** Soit $(u_k)$ de Cauchy. Avec $\varepsilon=1$, il existe $N$ tel que $d(u_p,u_q)<1$, donc $u_p=u_q$, pour $p,q\ge N$. La suite est constante à partir du rang $N$, donc elle converge.

**2.** Soient $x=x_m$ et $y=x_n$ avec $m\ne n$. Alors $m+1\ne n+1$ et
$$d(f(x),f(y))=1+\frac1{m+1}+\frac1{n+1}<1+\frac1m+\frac1n=d(x,y).$$
Mais $f(x_n)=x_{n+1}\ne x_n$ pour tout $n$ : $f$ n'a pas de point fixe.

**3.** On pose $g(x_1)=x_1$ et $g(x_n)=x_{n+1}$ pour $n\ge2$.

- **Diminution stricte.** Si $m\ne n$ sont tous deux $\ge2$, c'est le calcul de la question 2. Si $m=1$ et $n\ge2$, alors $n+1\ne1$ et $d(g(x_1),g(x_n))=1+1+\frac1{n+1}<1+1+\frac1n=d(x_1,x_n)$.
- **Point fixe :** $a=x_1$.
- **Divergence.** Si $x=x_n$ avec $n\ge2$, alors $g^k(x_n)=x_{n+k}$. Deux termes distincts de cette suite sont à distance $>1$ : elle n'est pas de Cauchy, donc elle diverge (toute suite convergente est de Cauchy).

**Piège.** Ici $d(f(x),f(y))<d(x,y)$ sans constante $C<1$ : le rapport tend vers $1$ quand $m,n\to+\infty$, donc le théorème de Picard ne s'applique pas.

## topo-td3-ex06

**Idée clé.** $\Phi$ garde la norme de la fonction constante $1$, à cause de $x=0$. En l'appliquant deux fois, on intègre une seconde fois et on gagne une constante $<1$.

On note $\|f\|=\sup_{[0,1]}|f|$, donc $d_\infty(f,h)=\|f-h\|$. L'application $\Phi$ est linéaire (linéarité de l'intégrale).

**$\Phi$ va bien de $E$ dans $E$.** Pour $x,y\in[0,1]$ :
$$\left|\frac1{1+t^2x^2}-\frac1{1+t^2y^2}\right|=\frac{t^2|y^2-x^2|}{(1+t^2x^2)(1+t^2y^2)}\le|y-x|\,|y+x|\le2|x-y|.$$
Donc $|\Phi f(x)-\Phi f(y)|\le2\|f\|\,|x-y|$ : $\Phi f$ est lipschitzienne, donc continue.

**1.** Soient $f=1$ (constante) et $h=0$. Alors $d_\infty(f,h)=1$. Mais $\Phi h=0$ et $\Phi f(0)=\int_0^1dt=1$, donc $d_\infty(\Phi f,\Phi h)\ge1=d_\infty(f,h)$. Aucune constante $C<1$ ne convient : $\Phi$ n'est pas contractante.

**2.** Soit $f\in E$. Pour tout $t\in[0,1]$, $|\Phi f(t)|\le\|f\|\int_0^1\frac{ds}{1+s^2t^2}$. De plus $\frac1{1+t^2x^2}\le1$. Donc, pour tout $x\in[0,1]$ :
$$|\Phi(\Phi f)(x)|\le\int_0^1|\Phi f(t)|\,dt\le C\|f\|\quad\text{avec}\quad C=\int_0^1\left(\int_0^1\frac{ds}{1+s^2t^2}\right)dt.$$

**On a $C<1$.** Pour $u\in[0,1]$, $\frac1{1+u}\le1-\frac u2$, car $(1+u)\left(1-\frac u2\right)=1+\frac{u(1-u)}2\ge1$. Avec $u=s^2t^2$ :
$$C\le1-\frac12\int_0^1\int_0^1s^2t^2\,ds\,dt=1-\frac12\cdot\frac13\cdot\frac13=\frac{17}{18}.$$
Par linéarité, $\|\Phi\Phi f-\Phi\Phi h\|=\|\Phi\Phi(f-h)\|\le\frac{17}{18}\|f-h\|$ : $\Phi\circ\Phi$ est contractante.

**3.** $E$ est complet : c'est $C_b([0,1],\mathbb R)$, car une fonction continue sur un segment est bornée, et $\mathbb R$ est complet ✓. $\Phi\circ\Phi$ est contractante de $E$ dans $E$ ✓. Elle a donc un unique point fixe $h$ (théorème de point fixe de Picard).

- **$h$ est un point fixe de $\Phi$ :** $\Phi\circ\Phi(\Phi h)=\Phi(\Phi\circ\Phi(h))=\Phi h$. Donc $\Phi h$ est un point fixe de $\Phi\circ\Phi$, et par unicité $\Phi h=h$.
- **Unicité :** si $\Phi k=k$, alors $\Phi\circ\Phi(k)=\Phi k=k$, donc $k=h$.

**Remarque.** Comme $\Phi(0)=0$, ce point fixe est la fonction nulle.

**Piège.** Dire seulement « $\frac1{1+s^2t^2}<1$ » ne suffit pas : il faut une constante $C<1$ indépendante de $x$ et de $f$.

## topo-td3-ex07

**Idée clé.** Les solutions du système sont les points fixes d'une application de $\mathbb R^2$, contractante pour la distance $d_1$.

On pose $F(x)=\left(\frac13\sin(x_1-x_2),\ \frac13\cos(x_1+x_2)\right)$ pour $x=(x_1,x_2)$. Le système s'écrit $F(x)=x$. On munit $\mathbb R^2$ de $d_1(x,y)=|x_1-y_1|+|x_2-y_2|$.

**$F$ est contractante.** On utilise $|\sin s-\sin t|\le|s-t|$ et $|\cos s-\cos t|\le|s-t|$ (inégalité des accroissements finis). Pour $x,y\in\mathbb R^2$ :
$$|F_1(x)-F_1(y)|\le\tfrac13|(x_1-y_1)-(x_2-y_2)|\le\tfrac13d_1(x,y),$$
$$|F_2(x)-F_2(y)|\le\tfrac13|(x_1-y_1)+(x_2-y_2)|\le\tfrac13d_1(x,y).$$
En additionnant, $d_1(F(x),F(y))\le\frac23d_1(x,y)$.

**Conclusion.** $(\mathbb R^2,d_1)$ est complet ✓ (produit fini d'espaces complets). $F$ va de $\mathbb R^2$ dans $\mathbb R^2$ ✓ et est contractante, avec $C=\frac23$ ✓. Donc $F$ a un unique point fixe (Picard) : le système a une unique solution.

**Piège.** Annoncer la distance choisie sur $\mathbb R^2$ avant de majorer : la constante en dépend.

## topo-td3-ex08

**Idée clé.** Picard à $t$ fixé. Ensuite, on intercale $f(s,x_t)$ et on absorbe le terme $C\,d(x_t,x_s)$ à gauche.

**1.** Soit $t\in\mathbb R$. L'application $x\mapsto f(t,x)$ va de $X$ dans $X$ ✓, $X$ est complet ✓, et elle est contractante de constante $C<1$ ✓ (hypothèse). Elle a donc un unique point fixe $x_t$ (Picard).

**2.** Soient $t,s\in\mathbb R$. Comme $x_t=f(t,x_t)$ et $x_s=f(s,x_s)$ :
$$d(x_t,x_s)=d(f(t,x_t),f(s,x_s))\le d(f(t,x_t),f(s,x_t))+\underbrace{d(f(s,x_t),f(s,x_s))}_{\le\,C\,d(x_t,x_s)}$$
(inégalité triangulaire, puis hypothèse à $s$ fixé). Donc $(1-C)\,d(x_t,x_s)\le d(f(t,x_t),f(s,x_t))$. On divise par $1-C>0$.

**Continuité en $t$.** On fixe $t$ et on fait tendre $s$ vers $t$. Alors $(s,x_t)\to(t,x_t)$ dans $\mathbb R\times X$, car leur distance est $|s-t|$. Comme $f$ est continue, $f(s,x_t)\to f(t,x_t)$. L'inégalité donne $d(x_t,x_s)\to0$ : l'application $t\mapsto x_t$ est continue en $t$.

**Piège.** Intercaler $f(s,x_t)$, où $x_t$ ne bouge pas. Avec $f(t,x_s)$, le point $x_s$ dépend de $s$, et la continuité de $f$ ne conclut plus directement.

## topo-td3-ex09

**Idée clé.** Si $X=\{x_n\}$ n'a pas de point isolé, les ouverts $X\setminus\{x_n\}$ sont denses et leur intersection est vide : c'est impossible par Baire.

**1.** Non. Dans $\mathbb R$, pour $q\in\mathbb Q$, soit $O_q=\mathbb R\setminus\{q\}$. Chaque $O_q$ est ouvert (rappel de l'énoncé) et dense, car $q=\lim\left(q+\frac1n\right)$. Mais $\bigcap_{q\in\mathbb Q}O_q=\mathbb R\setminus\mathbb Q$ n'est pas ouvert : il contient $\sqrt2$, et tout intervalle ouvert centré en $\sqrt2$ contient un rationnel.

**2.** Par l'absurde, on suppose $\mathbb R=\{x_n:n\in\mathbb N\}$. Pour tout $n$, $O_n=\mathbb R\setminus\{x_n\}$ est ouvert et dense (question 1). $\mathbb R$ est complet ✓, donc $\bigcap_nO_n$ est dense dans $\mathbb R$ (Baire), en particulier non vide. Or $\bigcap_nO_n=\mathbb R\setminus\{x_n:n\in\mathbb N\}=\emptyset$. Contradiction.

**3.** Soit $X=\{x_n:n\in\mathbb N\}$ un espace métrique complet, non vide et dénombrable. Par l'absurde, on suppose qu'il n'a aucun point isolé.

- **$O_n=X\setminus\{x_n\}$ est ouvert** (rappel de l'énoncé).
- **$O_n$ est dense.** Tout $x\ne x_n$ est dans $O_n$. Pour $x_n$ : ce point n'est pas isolé, donc tout voisinage $V$ de $x_n$ contient un point différent de $x_n$, c'est-à-dire un point de $O_n$. Donc $x_n\in\overline{O_n}$.

$X$ est complet ✓, donc $\bigcap_nO_n$ est dense dans $X$ (Baire), et non vide car $X\ne\emptyset$. Or $\bigcap_nO_n=\emptyset$. Contradiction : $X$ a au moins un point isolé.

**Piège.** La densité de $X\setminus\{x\}$ équivaut à « $x$ n'est pas isolé ». C'est là que sert l'hypothèse.

## topo-td3-ex10

**Idée clé.** Baire donne un intervalle $]a,b[$ sur lequel $|f(px)|\le\varepsilon$ pour tout $p\ge n$. Les intervalles $]pa,pb[$ finissent par se chevaucher et recouvrent tout un voisinage de $+\infty$.

Soit $\varepsilon>0$.

**1. $F_n$ est fermé.** Pour $p$ fixé, $x\mapsto|f(px)|$ est continue sur $[1,+\infty[$, donc $\{x\ge1:|f(px)|\le\varepsilon\}$ est fermé (image réciproque du fermé $[0,\varepsilon]$). $F_n$ est l'intersection de ces fermés pour $p\ge n$.

**2. $\bigcup_nF_n=[1,+\infty[$.** Si $x\ge1$, $f(px)\to0$ quand $p\to+\infty$ (hypothèse), donc il existe $n$ tel que $|f(px)|\le\varepsilon$ pour tout $p\ge n$, c'est-à-dire $x\in F_n$.

**3. Baire.** $[1,+\infty[$ est un fermé de $\mathbb R$ complet, donc il est complet ✓. Il est réunion dénombrable des fermés $F_n$ ✓. Donc l'un d'eux est d'intérieur non vide dans $[1,+\infty[$. Il contient alors un intervalle $]a,b[$ avec $1\le a<b$. Ainsi
$$|f(y)|\le\varepsilon\quad\text{pour tout }y\in\,]pa,pb[\text{ et tout }p\ge n.$$

**4. Les intervalles se chevauchent.** On choisit un entier $p_0\ge\max(n,1)$ avec $p_0>\frac a{b-a}$. Pour $p\ge p_0$, $p(b-a)>a$, donc $(p+1)a<pb$. Soit $y>p_0a$, et soit $p$ le plus grand entier tel que $pa<y$. Alors $p\ge p_0$ et $y\le(p+1)a<pb$, donc $y\in\,]pa,pb[$.

**Conclusion.** Pour tout $y>p_0a$, $|f(y)|\le\varepsilon$. Comme $\varepsilon>0$ est quelconque, $\lim_{x\to+\infty}f(x)=0$.

**Piège.** L'étape 4 est indispensable : sans chevauchement, on ne contrôle $f$ que sur des intervalles séparés.

## topo-exam2021-22-ex03

**Idée clé.** Baire force un $F_n$ à contenir une boule. Un sous-espace vectoriel qui contient une boule est l'espace entier.

**Hors des chapitres 1 et 2.** La question 1 utilise un résultat du chapitre 5 : tout sous-espace de dimension finie d'un espace vectoriel normé est complet. Pour l'examen du 7 janvier, l'admettre et travailler les questions 2 et 3.

**Numérotation.** L'énoncé écrit $n\in\mathbb N$ mais commence $F_n$ à $f_1$ : on numérote la famille à partir de $1$, avec $F_0=\{0\}$.

**1.** $F_n$ est de dimension finie ($\le n$), donc complet (chapitre 5), donc fermé dans $E$ (un sous-espace complet est fermé).

**2.** Soit $x\in E$. C'est une combinaison linéaire **finie** des $f_k$ (hypothèse). Si $n$ est le plus grand indice utilisé, $x\in F_n$. Donc $E=\bigcup_nF_n$.

$E$ est complet ✓ (Banach) et réunion dénombrable ✓ de fermés ✓ (question 1). Donc il existe $n$ tel que $F_n$ soit d'intérieur non vide (Baire, version recouvrement).

**3.** Il existe donc $x\in F_n$ et $r>0$ avec $B(x,r)\subset F_n$.

- **$B(0,r)\subset F_n$ :** si $\|z\|<r$, alors $x+z\in B(x,r)\subset F_n$, donc $z=(x+z)-x\in F_n$ ($F_n$ est un sous-espace vectoriel).
- **$E\subset F_n$ :** si $y\in E$ et $y\ne0$, alors $z=\frac r{2\|y\|}y$ vérifie $\|z\|=\frac r2<r$, donc $z\in F_n$ et $y=\frac{2\|y\|}rz\in F_n$.

Donc $E=F_n$ est de dimension finie : c'est absurde. Un espace de Banach de dimension infinie n'est pas engendré par un ensemble dénombrable.

**4.** $\mathbb C[X]$ est de dimension infinie (la famille $(X^k)_{k\in\mathbb N}$ est libre), et il est engendré par la famille dénombrable $(X^k)_{k\in\mathbb N}$. S'il était complet pour une norme, ce serait un espace de Banach de dimension infinie engendré par un ensemble dénombrable : c'est impossible d'après la question 3.

**Piège.** Dans la question 2, la somme **finie** est ce qui donne $x\in F_n$ pour un certain $n$.

## topo-partiel2021-22-ex01

**Idée clé.** $D_n$ est le disque fermé de centre $c_n=\left(\frac1n,\frac1n\right)$ et de rayon $\frac\lambda n$. Tout dépend de l'appartenance de $(0,0)$ aux $D_n$, c'est-à-dire de $\lambda\ge\sqrt2$.

L'énoncé ne donne pas le signe de $\lambda$. On prend $\lambda\ge0$ ; sinon, remplacer $\lambda$ par $|\lambda|$, car seul $\lambda^2$ intervient.

**1.** $\overline{D_n}=D_n$ et $\mathring D_n=\left\{(x,y):\left(x-\frac1n\right)^2+\left(y-\frac1n\right)^2<\frac{\lambda^2}{n^2}\right\}$ (vide si $\lambda=0$).

**2. $D_{n+1}\subset D_n\iff\lambda\ge\sqrt2$.**

On pose $\rho_n=\frac\lambda n$ et $\ell=\|c_{n+1}-c_n\|=\sqrt2\left(\frac1n-\frac1{n+1}\right)>0$. On montre que $D_{n+1}\subset D_n\iff\ell+\rho_{n+1}\le\rho_n$.

- **$\Leftarrow$ :** si $z\in D_{n+1}$, $\|z-c_n\|\le\|z-c_{n+1}\|+\ell\le\rho_{n+1}+\ell\le\rho_n$ (inégalité triangulaire).
- **$\Rightarrow$ :** le point $z=c_{n+1}+\frac{\rho_{n+1}}\ell(c_{n+1}-c_n)$ est dans $D_{n+1}$. Or $z-c_n=\left(1+\frac{\rho_{n+1}}\ell\right)(c_{n+1}-c_n)$, donc $\|z-c_n\|=\ell+\rho_{n+1}$. Comme $z\in D_n$, $\ell+\rho_{n+1}\le\rho_n$.

La condition s'écrit $\sqrt2\left(\frac1n-\frac1{n+1}\right)\le\lambda\left(\frac1n-\frac1{n+1}\right)$, c'est-à-dire $\lambda\ge\sqrt2$.

**3. $U=\bigcup_nD_n$ est fermé si et seulement si $\lambda\ge\sqrt2$.**

- **Si $\lambda\ge\sqrt2$ :** les $D_n$ sont décroissants (question 2), donc $U=D_1$, qui est fermé.
- **Si $\lambda<\sqrt2$ :** $\|(0,0)-c_n\|=\frac{\sqrt2}n>\frac\lambda n$, donc $(0,0)\notin D_n$ pour tout $n$, et $(0,0)\notin U$. Mais $c_n\in D_n\subset U$ et $c_n\to(0,0)$. Donc $(0,0)\in\overline U\setminus U$, et $U$ n'est pas fermé.

**Adhérence si $\lambda<\sqrt2$ : $\overline U=U\cup\{(0,0)\}$.** On vient de voir l'inclusion $\supset$. Pour $\subset$, soit $z\in\overline U$ et $(z_k)$ une suite de $U$ avec $z_k\to z$. Pour chaque $k$, on choisit $n_k$ avec $z_k\in D_{n_k}$.

- Si une même valeur $n$ est prise par une infinité de $n_k$, une suite extraite de $(z_k)$ est dans $D_n$, fermé, donc $z\in D_n\subset U$.
- Sinon, chaque valeur est prise un nombre fini de fois, donc $n_k\to+\infty$. Alors $\|z_k\|\le\|z_k-c_{n_k}\|+\|c_{n_k}\|\le\frac{\lambda+\sqrt2}{n_k}\to0$, donc $z=(0,0)$.

**Piège.** Une réunion infinie de fermés n'est pas forcément fermée : il faut chercher le point limite qui manque, ici $(0,0)$.

## topo-partiel2021-22-ex02

**Idée clé.** On approche $x$ par des points de $A$, où $f$ et $g$ sont égales, et on passe à la limite.

Soit $x\in X$.

1. Il existe une suite $(a_n)$ de $A$ avec $a_n\to x$ ($\bar A=X$ et caractérisation séquentielle de l'adhérence).
2. $f(a_n)\to f(x)$ et $g(a_n)\to g(x)$ ($f$ et $g$ continues).
3. $f(a_n)=g(a_n)$ pour tout $n$ ($a_n\in A$). Donc $f(x)=g(x)$ (unicité de la limite dans l'espace métrique $Y$).

Donc $f=g$ sur $X$.

**Autre méthode.** $F=\{x:\delta(f(x),g(x))=0\}$ est l'image réciproque du fermé $\{0\}$ par l'application continue $x\mapsto\delta(f(x),g(x))$. C'est un fermé qui contient $A$, donc il contient $\bar A=X$.

**Piège.** Citer l'unicité de la limite : c'est elle qui conclut.

## topo-partiel2021-22-ex03

**Idée clé.** Un fermé est déterminé par la fonction $x\mapsto d(x,A)$, car $A=\{x:d(x,A)=0\}$.

**Préliminaire.** Si $A$ est fermé et non vide, $d(x,A)=0\iff x\in A$. En effet, $d(x,A)=0$ si et seulement si, pour tout $\varepsilon>0$, il existe $a\in A$ avec $d(x,a)<\varepsilon$, c'est-à-dire $x\in\bar A=A$.

**1. $\delta$ est une distance sur $\mathcal F$.**

- **Elle est bien définie :** $0\le d(x,A)\le C$ et $0\le d(x,B)\le C$, donc $|d(x,A)-d(x,B)|\le C$, et la borne supérieure est finie ($X$ borné, $A$ et $B$ non vides).
- **Positivité et symétrie :** elles viennent de la valeur absolue.
- **Séparation :** si $\delta(A,B)=0$, alors $d(x,A)=d(x,B)$ pour tout $x\in X$. Donc $x\in A\iff d(x,A)=0\iff d(x,B)=0\iff x\in B$ (préliminaire), et $A=B$. Réciproquement, $\delta(A,A)=0$.
- **Inégalité triangulaire :** soient $A,B,G\in\mathcal F$. Pour tout $x\in X$ :
$$|d(x,A)-d(x,B)|\le|d(x,A)-d(x,G)|+|d(x,G)-d(x,B)|\le\delta(A,G)+\delta(G,B).$$
On prend la borne supérieure en $x$ : $\delta(A,B)\le\delta(A,G)+\delta(G,B)$.

**2.** Pour $x\in X$, $\{x\}$ est fermé et non vide, donc $\{x\}\in\mathcal F$. De plus $d(z,\{x\})=d(z,x)$. Soient $x,y\in X$.

- Pour tout $z\in X$, $|d(z,x)-d(z,y)|\le d(x,y)$ (second triangle), donc $\delta(\{x\},\{y\})\le d(x,y)$.
- Pour $z=x$, on obtient $|0-d(x,y)|=d(x,y)$, donc $\delta(\{x\},\{y\})\ge d(x,y)$.

Donc $\delta(\{x\},\{y\})=d(x,y)$ : c'est une isométrie.

**Piège.** Sans « fermés », la séparation tombe : $A$ et $\bar A$ donnent la même fonction $d(\cdot,A)$.

## topo-partiel2021-22-ex04

**Idée clé.** On écrit l'équation sous la forme $f=T(f)$, avec $T$ contractante de constante $|\lambda|$.

On note $E=\mathcal C([0,1],\mathbb R)$. Pour $f\in E$, on pose $T(f)(t)=g(t)+\lambda f(t^2)$. L'équation s'écrit $T(f)=f$.

- **$T$ va de $E$ dans $E$ ✓ :** si $t\in[0,1]$, $t^2\in[0,1]$, donc $T(f)$ est définie. Elle est continue (composée et somme de fonctions continues).
- **$T$ est contractante ✓ :** pour $f,h\in E$ et $t\in[0,1]$,
$$|T(f)(t)-T(h)(t)|=|\lambda|\,|f(t^2)-h(t^2)|\le|\lambda|\,d_\infty(f,h).$$
On prend la borne supérieure en $t$ : $d_\infty(T(f),T(h))\le|\lambda|\,d_\infty(f,h)$, avec $|\lambda|<1$. (Si $\lambda=0$, $T$ est constante ; elle est contractante avec $C=\frac12$, par exemple.)
- **$(E,d_\infty)$ est complet ✓** (rappel de l'énoncé).

Donc $T$ a un unique point fixe (Picard) : il existe une unique $f\in E$ telle que $f(t)-\lambda f(t^2)=g(t)$ pour tout $t\in[0,1]$.

**Piège.** Vérifier que $T(f)$ est bien dans $E$ avant d'appliquer Picard.

## topo-partiel2022-23-ex02

**Idée clé.** Le second triangle transporte le caractère de Cauchy de $X$ vers $\mathbb R$. La fonction $f$ mesure la distance à la « limite manquante ».

**1.** Soit $x\in X$. Pour tous $p,q$ :
$$|d(x,u_p)-d(x,u_q)|\le d(u_p,u_q)$$
(second triangle). Comme $(u_n)$ est de Cauchy, $(d(x,u_n))_n$ est de Cauchy dans $\mathbb R$. Elle converge, car $\mathbb R$ est complet.

**2.** Soient $x,y\in X$. Pour tout $n$, $|d(x,u_n)-d(y,u_n)|\le d(x,y)$ (second triangle). On passe à la limite en $n$ : $|f(x)-f(y)|\le d(x,y)$. Donc $f$ est 1-lipschitzienne.

**3. $\inf f=0$.** On a $f\ge0$ (limite de réels positifs). Soit $\varepsilon>0$. Il existe $N$ tel que $d(u_N,u_n)<\varepsilon$ pour tout $n\ge N$ ($(u_n)$ de Cauchy). Quand $n\to+\infty$, $f(u_N)\le\varepsilon$. Donc $\inf_Xf\le\varepsilon$ pour tout $\varepsilon>0$, et $\inf_Xf=0$.

**Quand est-elle atteinte ?** $f(x)=0\iff d(x,u_n)\to0\iff u_n\to x$. La borne est donc atteinte si et seulement si $(u_n)$ converge dans $X$, et elle l'est alors seulement en sa limite.

**4.** Si $X$ n'est pas complet, il existe une suite de Cauchy $(u_n)$ qui ne converge pas dans $X$. Soit $f$ la fonction associée. D'après la question 3, $f(x)>0$ pour tout $x\in X$. On pose $g=\frac1f$.

- **$g$ est continue :** $f$ est continue (lipschitzienne) et ne s'annule pas.
- **$g$ n'est pas bornée :** pour tout $M>0$, il existe $x$ avec $f(x)<\frac1M$ (car $\inf f=0$), donc $g(x)>M$.

**Piège.** Dans la question 3, fixer $N$, puis faire tendre $n$ vers $+\infty$ : l'inégalité stricte devient large.

## topo-partiel2022-23-ex04

**Idée clé.** L'adhérence d'un ensemble rare est un fermé d'intérieur vide. Son complémentaire est un ouvert dense : on peut appliquer Baire.

On suppose $X$ non vide (l'espace vide est à exclure). Par l'absurde, soit $X=\bigcup_{n\in\mathbb N}R_n$ avec tous les $R_n$ rares. On pose $O_n=X\setminus\overline{R_n}$.

- **$O_n$ est ouvert** (complémentaire d'un fermé).
- **$O_n$ est dense :** $\overline{O_n}=\overline{\left(\overline{R_n}\right)^c}=\left(\mathring{\overline{R_n}}\right)^c=\emptyset^c=X$ (dualité intérieur/adhérence, puis $R_n$ rare).

$X$ est complet ✓, donc $\bigcap_nO_n$ est dense dans $X$ (Baire). Elle est donc non vide, car $X\ne\emptyset$. Or
$$\bigcap_nO_n=\left(\bigcup_n\overline{R_n}\right)^c\subset\left(\bigcup_nR_n\right)^c=\emptyset$$
(De Morgan, puis $R_n\subset\overline{R_n}$). Contradiction.

**Piège.** Appliquer Baire aux $\overline{R_n}$, pas aux $R_n$, qui ne sont pas forcément fermés.

## topo-partiel2023-24-ex03

**Idée clé.** Si $a$ est le point fixe de $f$, alors $g(a)$ est aussi un point fixe de $f$, donc $g(a)=a$.

1. $X$ est complet ✓ et $f$ est contractante de $X$ dans $X$ ✓, donc $f$ a un unique point fixe $a$ (Picard).
2. $f(g(a))=g(f(a))=g(a)$ ($f\circ g=g\circ f$, puis $f(a)=a$). Donc $g(a)$ est un point fixe de $f$.
3. Par unicité du point fixe de $f$, $g(a)=a$.

Donc $a$ est un point fixe commun à $f$ et $g$.

**Remarque.** C'est le seul point fixe commun, car $f$ n'en a qu'un. La preuve n'utilise pas que $g$ est contractante.

**Piège.** Ne pas partir de deux points fixes $a$ et $b$ en les supposant égaux : c'est l'unicité pour $f$ qui le prouve.

## topo-partiel2023-24-ex05

**Idée clé.** On inverse la récurrence : $u_n=\sqrt{100+u_{n+1}-\sin n}$. Les suites cherchées sont les points fixes de $f$, et la racine carrée est contractante loin de $0$.

**1.** $X$ est l'ensemble des applications de $\mathbb N$ dans $[10,11]$, toutes bornées : $X=\mathcal B(\mathbb N,[10,11])$, avec la distance de la borne supérieure. $[10,11]$ est fermé dans $\mathbb R$ complet, donc complet ✓. Donc $X$ est complet ($\mathcal B(X,Y)$ est complet si $Y$ l'est).

**2. $f$ est bien définie.** Soit $(u_n)\in X$. Comme $u_{n+1}\in[10,11]$ et $\sin n\in[-1,1]$ :
$$109\le100+u_{n+1}-\sin n\le112.$$
Ce nombre est positif, donc $v_n$ existe. De plus $10=\sqrt{100}\le v_n\le\sqrt{121}=11$ (la racine est croissante). Donc $(v_n)\in X$.

**$f$ est contractante.** Soient $u,u'\in X$ et $v=f(u)$, $v'=f(u')$. Pour tout $n$, en multipliant par la quantité conjuguée :
$$|v_n-v'_n|=\frac{|u_{n+1}-u'_{n+1}|}{v_n+v'_n}\le\frac1{20}|u_{n+1}-u'_{n+1}|\le\frac1{20}d_\infty(u,u')$$
(car $v_n,v'_n\ge10$). On prend la borne supérieure en $n$ : $d_\infty(f(u),f(u'))\le\frac1{20}d_\infty(u,u')$.

**3.** $X$ est complet ✓ et $f$ est contractante de $X$ dans $X$ ✓, donc $f$ a un unique point fixe (Picard). Or, pour $(u_n)\in X$, comme $u_n\ge0$ :
$$f(u)=u\iff\forall n,\ u_n^2=100+u_{n+1}-\sin n\iff\forall n,\ u_{n+1}=u_n^2-100+\sin n.$$
Les points fixes de $f$ sont donc exactement les suites de la récurrence qui restent dans $[10,11]$.

- **Existence :** le premier terme $u_0$ du point fixe convient.
- **Unicité :** si $u_0'$ convient aussi, la suite qu'il définit est un point fixe de $f$, donc c'est la même suite, et $u_0'=u_0$.

**Piège.** Dans la question 3, écrire l'équivalence entre « point fixe de $f$ » et « vérifie la récurrence et reste dans $[10,11]$ » : sans elle, on ne conclut pas sur $u_0$.

## topo-uvsq-td1-ex16q2

**Idée clé.** Sens direct : par les suites. Réciproque : si $f$ n'est pas continue en $x$, une suite qui le montre fournit une partie $A$ qui contredit l'inclusion.

**$\Rightarrow$** On suppose $f$ continue. Soient $A\subset X$ et $x\in\overline A$. Il existe $(a_n)$ dans $A$ avec $a_n\to x$ (caractérisation séquentielle de l'adhérence). Alors $f(a_n)\to f(x)$ ($f$ continue), avec $f(a_n)\in f(A)$. Donc $f(x)\in\overline{f(A)}$.

**$\Leftarrow$** On suppose $f(\overline A)\subset\overline{f(A)}$ pour toute partie $A$. Par l'absurde, soit $x$ un point où $f$ n'est pas continue. Il existe $\varepsilon>0$ tel que, pour tout $n\ge1$, il existe $x_n$ avec
$$\|x_n-x\|<\tfrac1n\quad\text{et}\quad\|f(x_n)-f(x)\|\ge\varepsilon$$
(négation de la continuité avec $\alpha=\frac1n$). On pose $A=\{x_n:n\ge1\}$.

- $x_n\to x$, donc $x\in\overline A$, et par hypothèse $f(x)\in\overline{f(A)}$.
- Donc il existe un point $f(x_n)$ de $f(A)$ avec $\|f(x_n)-f(x)\|<\varepsilon$ (définition d'un point adhérent). Contradiction.

Donc $f$ est continue.

**Autre méthode pour $\Leftarrow$.** Soit $F$ un fermé et $A=f^{-1}(F)$. Alors $f(\overline A)\subset\overline{f(A)}\subset\overline F=F$, donc $\overline A\subset f^{-1}(F)=A$ : $f^{-1}(F)$ est fermé, et $f$ est continue.

**Piège.** Pour la réciproque, c'est à toi de choisir la partie $A$ : l'hypothèse est vraie pour toutes les parties.

## topo-uvsq-td3-ex01q1

**Idée clé.** $f_p$ et $f_q$ ne diffèrent que sur un petit intervalle, où leur écart est au plus $1$.

Soient $q\ge p\ge1$. Si $x\le0$, $f_p(x)=f_q(x)=0$. Si $x\ge\frac1p$, alors $x\ge\frac1q$, donc $f_p(x)=f_q(x)=1$. Sur $\left[0,\frac1p\right]$, les deux fonctions sont à valeurs dans $[0,1]$, donc $|f_p-f_q|\le1$. Ainsi
$$\|f_p-f_q\|_1=\int_0^{1/p}|f_p(t)-f_q(t)|\,dt\le\frac1p.$$

Soit $\varepsilon>0$. On choisit $N>\frac1\varepsilon$. Pour tous $q\ge p\ge N$, $\|f_p-f_q\|_1\le\frac1p\le\frac1N<\varepsilon$. Donc $(f_n)$ est de Cauchy.

**Remarque.** La valeur exacte est $\frac1{2p}-\frac1{2q}$.

**Piège.** Majorer pour **tous** $p,q\ge N$, pas seulement $\|f_{n+1}-f_n\|_1$.

## topo-uvsq-td3-ex01q2

**Idée clé.** La seule limite possible vaut $0$ avant $0$ et $1$ après : elle n'est pas continue.

Par l'absurde, on suppose l'espace complet. La suite de Cauchy $(f_n)$ converge alors vers une fonction $f\in\mathcal C([-1,1])$ pour $\|\cdot\|_1$.

- **$f=0$ sur $[-1,0]$.** Pour tout $n$, $f_n=0$ sur $[-1,0]$, donc $\int_{-1}^0|f|=\int_{-1}^0|f-f_n|\le\|f-f_n\|_1\to0$. Donc $\int_{-1}^0|f|=0$. Comme $|f|$ est continue et positive, $f=0$ sur $[-1,0]$.
- **$f=1$ sur $]0,1]$.** Soit $a\in\,]0,1[$. Si $n\ge\frac1a$, $f_n=1$ sur $[a,1]$, donc $\int_a^1|f-1|=\int_a^1|f-f_n|\le\|f-f_n\|_1\to0$. Donc $f=1$ sur $[a,1]$ (même argument). Comme $a$ est quelconque, $f=1$ sur $]0,1]$.

Alors $f(0)=0$, mais $f(x)\to1$ quand $x\to0^+$ : $f$ n'est pas continue en $0$. Contradiction. Donc $(\mathcal C([-1,1]),\|\cdot\|_1)$ n'est pas complet.

**Piège.** Dire « la limite simple n'est pas continue » ne suffit pas : la convergence est au sens de $\|\cdot\|_1$, il faut identifier $f$ avec les intégrales.

## topo-uvsq-cc2-2025-ex02q0

**Idée clé.** Donner les trois hypothèses (espace complet, application de l'espace dans lui-même, contractante) et la conclusion.

**Théorème de point fixe de Picard.** Soient $(X,d)$ un espace métrique complet non vide et $f:X\to X$ une application contractante : il existe $C\in\,]0,1[$ tel que
$$\forall x,y\in X,\quad d(f(x),f(y))\le C\,d(x,y).$$
Alors $f$ possède un unique point fixe : il existe un unique $a\in X$ tel que $f(a)=a$.

**Complément.** Pour tout $u_0\in X$, la suite définie par $u_{n+1}=f(u_n)$ converge vers $a$, et $d(u_n,a)\le C^nd(u_0,a)$.

**Piège.** $C$ ne dépend pas de $x$ et $y$, et $C<1$ strictement. La condition $d(f(x),f(y))<d(x,y)$ ne suffit pas.
