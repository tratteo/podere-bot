// PodereBot IO - case parametrico, revisione D
//
//   openscad -o tray.stl -D 'part="tray"' case.scad
//   openscad -o lid.stl  -D 'part="lid"'  case.scad
//   part="assembly" mostra il corpo con Pi, scheda e componenti in trasparenza, per controllo.
//
// Riferimento: coordinate della SCHEDA (come in KiCad, origine nell'angolo in alto a sinistra
// della scheda, x verso destra, y verso il basso). La scheda e' 80 x 60:
//   - il Raspberry occupa x 15..100 e y 0..56, quindi sporge a destra della scheda di 20 mm
//     (prese USB ed Ethernet) e la scheda sporge di 15 mm a sinistra (lato micro-SD) e di 4 mm
//     davanti (oltre la fila dei morsetti);
//   - x = 0..80, y = 0 in alto (lato connettore 40 pin), y = 60 davanti (lato morsetti J2-J5).
// Nel case la y cresce verso il fronte: case_y = cy0 + (60 - py).
//
// Montaggio, dal basso verso l'alto:
//   4 viti M2,5 x 10 dal fondo -> Pi -> 4 distanziali M2,5 F-F da 11 mm
//   -> scheda -> 4 distanziali M2,5 M-F da 20 mm (il maschio entra nei primi)
//   -> coperchio -> 4 viti M2,5 x 6 nei distanziali.
// Il case non regge niente: Pi, scheda e coperchio sono serrati dai distanziali.
//
// Revisione C: sei rele' Finder 32.21 (10,7 mm sopra la scheda), il corpo e' piu' largo di 15 mm
// a sinistra per i fori e per J7/J10, e di 4 mm davanti per i morsetti J2-J5.
// Revisione D: 11,5 mm in piu' fra J7 e la parete sinistra (i fili con puntalino devono piegare)
// e coperchio 5 mm piu' alto, perche' un connettore Dupont su J10 arriva a circa 16,5 mm.
// Dopo la validazione: feritoie di dietro sopra la scheda, foro di J10 piu' alto, pilastrino sotto
// la sporgenza sinistra, angoli interni raggiati, appoggi da 6, segno di verso sul coperchio,
// feritoie d'ingresso al posto dello sportello della micro-SD.

$fn = 64;
part = "tray"; // [tray, lid, assembly]

// --- Raspberry Pi 3 B+ (scheda prodotto RP-008338 e product brief)
pi_w = 85;
pi_d = 56;
pi_t = 1.6;
// fori del Pi in coordinate scheda: passo 58 x 49, 3,5 mm dai bordi del Pi
holes = [[18.5, 3.5], [76.5, 3.5], [18.5, 52.5], [76.5, 52.5]];

// --- scheda
board_w = 80;
board_d = 60;
board_t = 1.6;

// --- distanziali e viti
standoff_low = 11;    // F-F fra Pi e scheda: 2,5 mm di base dei pin + 8,5 mm di connettore femmina
standoff_high = 20;   // M-F fra scheda e coperchio: J10 con il Dupont infilato arriva a circa 16,5 mm,
                      // F1 a 14, C1 a 12, i rele' a 10,7; restano 3,5 mm per la piega del cavetto
screw_clear = 2.8;    // passaggio M2,5
lid_hole = 3.0;       // foro vite nel coperchio: 3,0 invece di 2,8, cosi' la mesh resta chiusa
head_d = 5.5;         // sede della testa delle viti dal fondo
head_h = 2.0;         // testa a croce ISO 7045 M2,5 del kit: Ø5,0 x 1,75. Con 2,3 il bordo della sede
                      // (Ø5,5) restava a 0,74 mm dal pavimento fuori dall'appoggio Ø6 e JLC3DP lo
                      // segnalava come parete sotto 0,8; con 2,0 sono 1,03 mm

// --- case
wall = 2.0;
r_out = 3.0;          // raggio esterno degli angoli
r_in = r_out - wall;  // raggio interno, concentrico: agli angoli la parete resta 2 mm (a spigolo vivo 1,59)
floor_t = 3.0;
boss_h = 3.0;         // spazio sotto il Pi (RAM e saldature del connettore sul lato inferiore)
boss_d = 6.0;         // appoggi sotto il Pi: la piazzola libera attorno ai fori del Pi e' Ø6
// pilastrino sotto la sporgenza sinistra della scheda, che regge J7 quando si stringono le viti.
// In x 9, y 23 passa /OC2 su F.Cu a 0,2 mm: x 8,5, y 28 e' il punto libero piu' vicino (piste F.Cu
// e B.Cu, via e pad a 3,06 mm dal centro) ed e' a meta' fra i due distanziali di sinistra (y 3,5 e 52,5)
prop = [8.5, 28];
prop_d = 5.0;
prop_gap = 0.0;       // aria fra la cima del pilastrino e la scheda: 0,2 se in prova la scheda si incurva
play_left = 14.0;     // scheda: bordo sinistro -> parete. Fra la faccia di J7 e la parete restano 14 mm:
                      // il filo con il puntalino (colletto 5-6 mm) esce e piega verso il foro
play_front = 4.0;     // scheda: bordo davanti -> parete (i fili dei morsetti girano qui)
play_back = 2.2;      // Pi: bordo di dietro -> parete
play_right = 3.0;     // Pi: bordo destro (prese USB) -> parete
lid_t = 2.4;
lip_h = 2.0;
lip_w = 1.6;
fit = 0.4;            // gioco del labbro: la tolleranza MJF e' circa +/-0,3, con FDM 0,3 basta
mark_t = 0.6;         // profondita' del segno di verso inciso sulla faccia esterna del coperchio
cable_d = 8.0;        // fori per i cavi, con passacavo in gomma o colla a caldo

// --- quote derivate
z_pi_bot = floor_t + boss_h;
z_pi_top = z_pi_bot + pi_t;
z_hat_bot = z_pi_top + standoff_low;
z_hat_top = z_hat_bot + board_t;
z_top = z_hat_top + standoff_high;     // il coperchio appoggia sui distanziali
wall_top = z_top - 0.2;                // e il bordo resta 0,2 mm sotto, cosi' serra sui distanziali

cx0 = wall + play_left;                // x = 0 della scheda
cy0 = wall + play_front;               // y = 60 della scheda (bordo davanti)
cav_x1 = cx0 + (15 + pi_w) + play_right;   // bordo destro delle prese USB
cav_y1 = cy0 + board_d + play_back;        // bordo di dietro del Pi
cav_x = cav_x1 - wall;
cav_y = cav_y1 - wall;
ext_x = cav_x + 2 * wall;
ext_y = cav_y + 2 * wall;

// coordinate scheda -> case
function bx(px) = cx0 + px;
function by(py) = cy0 + (board_d - py);
// coordinate Pi -> case (il Pi comincia a 15 mm dal bordo sinistro della scheda)
function px_pi(x) = bx(15 + x);
function py_pi(y) = by(y);

// ---------------------------------------------------------------- corpo
module tray() {
    difference() {
        union() {
            difference() {
                rounded_box(ext_x, ext_y, wall_top, r_out);
                translate([wall, wall, floor_t]) rounded_box(cav_x, cav_y, wall_top, r_in);
            }
            // pilastrini sotto il Pi e sotto i distanziali
            for (h = holes) translate([bx(h[0]), by(h[1]), floor_t - 0.01]) cylinder(d = boss_d, h = boss_h + 0.01);
            // pilastrino sotto la scheda, a sinistra del Pi: arriva al piano inferiore della scheda
            translate([bx(prop[0]), by(prop[1]), floor_t - 0.01]) cylinder(d = prop_d, h = z_hat_bot - prop_gap - floor_t + 0.01);
            mount_tabs();
        }
        // viti dal fondo, con la sede della testa
        for (h = holes) translate([bx(h[0]), by(h[1]), 0]) {
            translate([0, 0, -1]) cylinder(d = screw_clear, h = floor_t + boss_h + 2);
            translate([0, 0, -1]) cylinder(d = head_d, h = head_h + 1);
        }
        front_cuts();
        right_cuts();
        left_cuts();
        back_vents();
    }
}

// lato y = 60 della scheda: micro-USB, HDMI, audio del Pi; sopra, i morsetti J2-J5
module front_cuts() {
    // micro-USB (Pi x 10,6) e HDMI (Pi x 32): finestre per la spina, non solo per la presa
    port_y(px_pi(10.6), 12, z_pi_top - 2.5, z_pi_top + 5.5);
    port_y(px_pi(32.0), 22, z_pi_top - 2.75, z_pi_top + 9.25);
    // audio (Pi x 53,5), foro tondo per lo spinotto
    translate([px_pi(53.5), -1, z_pi_top + 3]) rotate([-90, 0, 0]) cylinder(d = 9, h = wall + 2);
    // finestra dei morsetti J2-J5: sulla scheda x 21,96..69,55, corpi DG301 alti 10 e profondi 8,9.
    // Ne escono solo i fili: la faccia dei corpi resta 7,4 mm dentro la parete
    translate([bx(19.5), -1, z_hat_top - 0.6]) cube([bx(71.5) - bx(19.5), wall + 2, 11.6]);
}

// lato x = 100 del Pi: 2 x 2 USB (y 2,5..15,5 e 20,5..33,5) ed Ethernet (y 37,75..53,75).
// Sopra le prese, a livello scheda, escono i cavi di J6 (1-Wire), J8 (K5) e J9 (K6), che dalla
// revisione D hanno l'ingresso dei fili rivolto proprio verso questa parete:
// il taglio delle USB arriva a z_pi_top + 16,5: la feritoia parte 2 mm piu' su, cosi' fra le due
// aperture resta una costola di 2 mm (nella rev C erano 0,6 mm, troppo fragili da stampare).
module right_cuts() {
    translate([ext_x - wall - 1, by(33.5) - 0.5, z_pi_top - 0.5]) cube([wall + 2, by(2.5) - by(33.5) + 1, 17]);
    translate([ext_x - wall - 1, by(53.75), z_pi_top - 0.5]) cube([wall + 2, by(37.75) - by(53.75), 15]);
    usb_top = z_pi_top - 0.5 + 17;
    translate([ext_x - wall - 1, by(48), usb_top + 2]) cube([wall + 2, by(6.5) - by(48), 6.5]);
}

// lato x = 0 della scheda: feritoie d'ingresso dell'aria sotto la sporgenza della scheda, il cavo
// di comando J7 e il cavetto Dupont di J10
module left_cuts() {
    // al posto dello sportello della micro-SD (29 mm dal bordo del Pi, non ci si arrivava):
    // 4 feritoie 3 x 10 da z 6 a 16, sulla scheda y 16,75..39,25, davanti al volume fra Pi e
    // scheda, che e' chiuso dietro dal 2x20 e dai distanziali ed e' aperto solo su questo lato,
    // sul fronte e a destra. L'aria entra qui in basso ed esce dal coperchio e dalle feritoie di dietro
    for (i = [0 : 3])
        translate([-1, by(39.25) + i * 6.5, z_pi_bot]) cube([wall + 2, 3, 10]);
    // J7 occupa y 7,1..38,7 sulla scheda: il cavo entra a meta'
    translate([-1, by(22.9), z_hat_top + 6]) rotate([0, 90, 0]) cylinder(d = cable_d, h = wall + 2);
    // J10 (puntalini +5V SIG GND) sta a y 43..51,8 e con il Dupont arriva a z 36,7: il foro va da
    // z 27,5 a 35,5, cosi' la flangia del passacavo (Ø11-13) resta sotto il labbro del coperchio
    // (z 38,2) e il cavetto scende di 5 mm in 17 mm, senza giro a U; sopra restano 4,5 mm di parete
    translate([-1, by(47.4), wall_top - 4.5 - cable_d / 2]) rotate([0, 90, 0]) cylinder(d = cable_d, h = wall + 2);
}

// lato di dietro (y = 0 della scheda): feritoie sopra il piano della scheda, da z 21,2 a 31,2.
// Piu' in basso non servono: fra Pi e scheda il 2x20 (x 21,56..73,45) e i due distanziali
// (x 18,5 e 76,5) chiudono il lato di dietro, e una feritoia li' vede solo la plastica del
// connettore a 2,6 mm. Sopra la scheda sfogano l'aria calda che sale dal processore lungo i bordi
// della scheda, insieme a quella delle bobine dei rele'
module back_vents() {
    for (i = [0 : 7])
        translate([bx(27) + i * 6.5, ext_y - wall - 1, z_hat_top + 1]) cube([3, wall + 2, 10]);
}

module port_y(cx, w, z0, z1) {
    translate([cx - w / 2, -1, z0]) cube([w, wall + 2, z1 - z0]);
}

// due alette a pavimento per il fissaggio a muro, fori da 4,5 mm
module mount_tabs() {
    for (side = [0, 1])
        translate([side == 0 ? -12 : ext_x - 0.6, ext_y / 2 - 10, 0])
            difference() {
                cube([12.01, 20, 3]);
                translate([side == 0 ? 6 : 6.01, 10, -1]) cylinder(d = 4.5, h = 5);
            };
}

// ---------------------------------------------------------------- coperchio
// Stampato capovolto: la faccia esterna sul piatto, il labbro verso l'alto.
module lid() {
    difference() {
        union() {
            rounded_box(ext_x, ext_y, lid_t, r_out);
            translate([0, 0, lid_t - 0.01])
                difference() {
                    // angoli esterni del labbro raggiati come il vano (r_in - fit): a spigolo vivo
                    // il gioco agli angoli scenderebbe da 0,4 a 0,15 mm
                    translate([wall + fit, wall + fit, 0]) rounded_box(cav_x - 2 * fit, cav_y - 2 * fit, lip_h, r_in - fit);
                    translate([wall + fit + lip_w, wall + fit + lip_w, -1])
                        cube([cav_x - 2 * fit - 2 * lip_w, cav_y - 2 * fit - 2 * lip_w, lip_h + 2]);
                }
        }
        // viti M2,5 x 6 nei distanziali alti (coordinate specchiate: il coperchio si stampa rovesciato)
        for (h = holes) translate([bx(h[0]), ext_y - by(h[1]), -1]) cylinder(d = lid_hole, h = lid_t + lip_h + 2);
        // feritoie sopra i sei rele': sulla scheda x 24,5..67,4 e y 10,2..46,4
        for (i = [0 : 6])
            translate([bx(26.5) + i * 6.4, ext_y - by(7.2), -1]) cube([2.4, by(7.2) - by(49), lid_t + 2]);
        // segno di verso, inciso perche' la faccia esterna sta sul piatto: tre frecce che
        // puntano al lato dei morsetti J2-J5. Disegnato in coordinate del case e specchiato in y,
        // cosi' si legge da fuori con il coperchio montato
        translate([0, ext_y, -1]) mirror([0, 1, 0]) linear_extrude(mark_t + 1) front_mark();
    }
}

// tre frecce verso il fronte (y = 0 del case), fra i due fori di davanti del coperchio
module front_mark() {
    // solo frecce: la scritta FRONTE incisa lasciava fra le lettere lamelle di nylon da 0,1-0,7 mm,
    // che JLC3DP segnala come pareti sotto 0,8
    for (dx = [-16, 0, 16]) translate([ext_x / 2 + dx, 0]) polygon([[-4, 10.5], [4, 10.5], [0, 4]]);
}

// ---------------------------------------------------------------- controllo visivo
module assembly() {
    tray();
    // Raspberry Pi e prese (alte: USB 16, Ethernet 13,5, HDMI 6,5, audio 6)
    color("green", 0.6) translate([bx(15), by(56), z_pi_bot]) cube([pi_w, pi_d, pi_t]);
    color("silver", 0.8) {
        translate([px_pi(10.6 - 4), by(56) - 1, z_pi_top]) cube([8, 6, 3]);
        translate([px_pi(32 - 7.5), by(56), z_pi_top]) cube([15, 11.5, 6.5]);
        translate([px_pi(53.5), by(56) - 2, z_pi_top + 3]) rotate([-90, 0, 0]) cylinder(d = 6, h = 14);
        for (cy = [9, 27]) translate([px_pi(70), by(cy + 6.5), z_pi_top]) cube([17, 13, 16]);
        translate([px_pi(66), by(45.75 + 8), z_pi_top]) cube([21, 16, 13.5]);
        translate([px_pi(7), by(50.5 + 2.5), z_pi_top]) cube([51, 5, 2.5]);   // pin header del Pi
    }
    // distanziali
    color("gold") for (h = holes) {
        translate([bx(h[0]), by(h[1]), z_pi_top]) cylinder(d = 5, h = standoff_low, $fn = 6);
        translate([bx(h[0]), by(h[1]), z_hat_top]) cylinder(d = 5, h = standoff_high, $fn = 6);
    }
    // scheda
    color("darkgreen", 0.7) translate([bx(0), by(board_d), z_hat_bot]) cube([board_w, board_d, board_t]);
    // connettore 2x20 sotto la scheda
    color("black", 0.8) hat_box(21.56, 73.44, 0.41, 6.58, z_pi_top + 2.5, z_hat_bot);
    // sei rele' 32.21: due colonne da tre, 10,7 mm sopra la scheda
    color("orange", 0.8) {
        for (col = [0, 1])
            for (row = [0, 1, 2])
                hat_box(24.47 + col * 22.10, 45.34 + col * 22.10, [10.15, 22.85, 35.81][row], [20.74, 33.44, 46.40][row],
                        z_hat_top, z_hat_top + 10.7);
    }
    color("royalblue", 0.8) {
        // J2-J5 in basso, J6/J8/J9 sul bordo destro, J7 a sinistra
        for (i = [0 : 3])
            hat_box(21.96 + i * 12, 33.55 + i * 12, 47.76, 56.66, z_hat_top, z_hat_top + 10);
        hat_box(67.59, 76.49, 6.71, 23.30, z_hat_top, z_hat_top + 10);    // J6 1-Wire
        hat_box(67.59, 76.49, 23.90, 35.49, z_hat_top, z_hat_top + 10);   // J8 K5
        hat_box(67.59, 76.49, 35.84, 47.43, z_hat_top, z_hat_top + 10);   // J9 K6
        hat_box(0.24, 9.12, 7.06, 38.65, z_hat_top, z_hat_top + 10);      // J7 uscite
    }
    color("red", 0.8) hat_box(1.19, 4.82, 43.09, 51.8, z_hat_top, z_hat_top + 16.5);  // J10 con il Dupont
    color("black") {
        hat_box(13.7, 23.51, 10.44, 33.87, z_hat_top, z_hat_top + 4.5);                    // U1
        translate([bx(9.6), by(54.5), z_hat_top]) cylinder(d = 6.3, h = 12);               // C1
        hat_box(26.55, 35.45, 6.83, 9.83, z_hat_top, z_hat_top + 14);                      // F1, il pezzo piu' alto senza J10
    }
}

module hat_box(x0, x1, y0, y1, z0, z1) {
    translate([bx(x0), by(y1), z0]) cube([x1 - x0, y1 - y0, z1 - z0]);
}

module rounded_box(w, d, h, r) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

if (part == "tray") tray();
else if (part == "lid") lid();
else assembly();


