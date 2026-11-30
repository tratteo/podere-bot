// PodereBot IO - case parametrico, revisione B
//
//   openscad -o tray.stl -D 'part="tray"' case.scad
//   openscad -o lid.stl  -D 'part="lid"'  case.scad
//   part="assembly" mostra il corpo con Pi, scheda e componenti in trasparenza, per controllo.
//
// Riferimento: vista dall'alto, origine nell'angolo del Pi lato micro-SD e lato micro-USB.
//   x lungo gli 85 mm del Pi (USB ed Ethernet a x = 85),
//   y lungo i 56 mm (connettore 40 pin vicino a y = 56, micro-USB/HDMI/audio a y = 0).
// Le coordinate della scheda HAT in KiCad (px, py, origine in alto a sinistra) diventano (px, 56 - py).
//
// Montaggio, dal basso verso l'alto (vedi README.md):
//   4 viti M2,5 x 10 dal fondo -> Pi -> 4 distanziali M2,5 F-F da 11 mm
//   -> scheda HAT -> 4 distanziali M2,5 M-F da 15 mm (il maschio entra nei primi)
//   -> coperchio -> 4 viti M2,5 x 6 nei distanziali.
// Il case non regge niente: Pi, scheda e coperchio sono serrati dai distanziali.
//
// Revisione B: sei rele' Finder 34.51 (11,5 mm sopra la scheda, sotto i 15 mm dei distanziali
// alti), i morsetti AUX 1 e AUX 2 sul bordo destro della HAT e il connettore a tre piedini J10
// sul bordo sinistro, con il suo foro passacavo.

$fn = 64;
part = "tray"; // [tray, lid, assembly]

// --- Raspberry Pi 3 B+ (scheda prodotto RP-008338 e product brief)
pi_w = 85;
pi_d = 56;
pi_t = 1.6;
holes = [[3.5, 3.5], [61.5, 3.5], [3.5, 52.5], [61.5, 52.5]];

// --- scheda HAT
pcb_w = 65;
pcb_t = 1.6;

// --- distanziali e viti
standoff_low = 11;    // F-F fra Pi e HAT: 2,5 mm di base dei pin + 8,5 mm di connettore femmina
standoff_high = 15;   // M-F fra HAT e coperchio: il pezzo piu' alto e' F1 (14 mm) piegato sulla scheda,
                      // i rele' 34.51 arrivano a 11,5 e C1 a 12
screw_clear = 2.8;    // passaggio M2,5
head_d = 5.5;         // sede della testa delle viti dal fondo
head_h = 2.0;

// --- case
wall = 2.0;
floor_t = 3.0;
boss_h = 3.0;         // spazio sotto il Pi (RAM e saldature del connettore sul lato inferiore)
play_x = 3.0;         // la micro-SD sporge di ~2,5 mm dal bordo sinistro
play_y = 2.2;
lid_t = 2.4;
lip_h = 2.0;
lip_w = 1.6;
fit = 0.3;            // gioco del labbro del coperchio
cable_d = 8.0;        // fori per i cavi, con passacavo in gomma o colla a caldo

// --- quote derivate
z_pi_bot = floor_t + boss_h;
z_pi_top = z_pi_bot + pi_t;
z_hat_bot = z_pi_top + standoff_low;
z_hat_top = z_hat_bot + pcb_t;
z_top = z_hat_top + standoff_high;     // il coperchio appoggia sui distanziali
wall_top = z_top - 0.2;                // e il bordo resta 0,2 mm sotto, cosi' serra sui distanziali

cav_x = pi_w + 2 * play_x;
cav_y = pi_d + 2 * play_y;
ext_x = cav_x + 2 * wall;
ext_y = cav_y + 2 * wall;
ox = wall + play_x;   // origine del Pi nel case
oy = wall + play_y;

function hat(px, py) = [ox + px, oy + pi_d - py];   // coordinate KiCad della HAT -> case

// ---------------------------------------------------------------- corpo
module tray() {
    difference() {
        union() {
            difference() {
                rounded_box(ext_x, ext_y, wall_top, 3);
                translate([wall, wall, floor_t]) cube([cav_x, cav_y, wall_top]);
            }
            for (h = holes) translate([ox + h[0], oy + h[1], floor_t - 0.01]) cylinder(d = 7, h = boss_h + 0.01);
            mount_tabs();
        }
        // viti dal fondo, con la sede della testa
        for (h = holes) translate([ox + h[0], oy + h[1], 0]) {
            translate([0, 0, -1]) cylinder(d = screw_clear, h = floor_t + boss_h + 2);
            translate([0, 0, -1]) cylinder(d = head_d, h = head_h + 1);
        }
        front_cuts();
        right_cuts();
        left_cuts();
        back_vents();
    }
}

// lato y = 0: micro-USB, HDMI, audio sul Pi; morsetti J2-J5 sopra
module front_cuts() {
    // micro-USB (x 10,6) e HDMI (x 32): finestre per la spina, non solo per la presa
    port_y(10.6, 12, z_pi_top - 2.5, z_pi_top + 5.5);
    port_y(32.0, 22, z_pi_top - 2.75, z_pi_top + 9.25);
    // audio (x 53,5), foro tondo per lo spinotto
    translate([ox + 53.5, -1, z_pi_top + 3]) rotate([-90, 0, 0]) cylinder(d = 9, h = wall + 2);
    // finestra dei morsetti J2-J5: sulla HAT occupano x da 8,6 a 55,3 (case 13,6-60,3)
    translate([ox + 7.6, -1, z_hat_top - 0.5]) cube([48.4, wall + 2, 12.5]);
}

// lato x = 85: 2 x 2 USB (y 9 e 27, alte 16 mm) ed Ethernet (y 45,75, alta 13,5 mm).
// Sopra le prese, a livello HAT, escono i cavi di J6 (sonda), J8 (AUX 1) e J9 (AUX 2):
// le prese arrivano a z_pi_top + 16, quindi la feritoia parte da z_hat_top + 4,5.
module right_cuts() {
    translate([ext_x - wall - 1, oy + 1.5, z_pi_top - 0.5]) cube([wall + 2, 34, 17]);
    translate([ext_x - wall - 1, oy + 37, z_pi_top - 0.5]) cube([wall + 2, 17.5, 15]);
    translate([ext_x - wall - 1, oy + 6, z_hat_top + 4.5]) cube([wall + 2, 40, 6.5]);
}

// lato x = 0: micro-SD sotto il Pi, cavo di comando J7 e cavo Dupont di J10
module left_cuts() {
    translate([-1, oy + 28 - 7.5, floor_t + 0.5]) cube([wall + 2, 15, z_pi_top + 1 - floor_t - 0.5]);
    // J7 occupa y da 21,5 a 53,1 nel riferimento del case: il cavo entra a meta'
    translate([-1, oy + 25, z_hat_top + 6]) rotate([0, 90, 0]) cylinder(d = cable_d, h = wall + 2);
    // J10 (connettore a tre piedini, +5V HEATING GND) sta a y 11,5-21,2: il cavetto Dupont
    // esce dal suo foro, 5 mm sopra la scheda
    translate([-1, oy + 8, z_hat_top + 5]) rotate([0, 90, 0]) cylinder(d = cable_d, h = wall + 2);
}

// lato y = 56: feritoie fra Pi e HAT, dove passa l'aria sopra il processore
module back_vents() {
    for (i = [0 : 7])
        translate([ox + 12 + i * 8, ext_y - wall - 1, z_pi_top + 1.5]) cube([3, wall + 2, 8]);
}

module port_y(cx, w, z0, z1) {
    translate([ox + cx - w / 2, -1, z0]) cube([w, wall + 2, z1 - z0]);
}

// due alette a pavimento per il fissaggio a muro, fori da 4,5 mm
module mount_tabs() {
    for (side = [0, 1])
        translate([side == 0 ? -12 : ext_x - 0.01, ext_y / 2 - 10, 0])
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
            rounded_box(ext_x, ext_y, lid_t, 3);
            translate([0, 0, lid_t - 0.01])
                difference() {
                    translate([wall + fit, wall + fit, 0]) cube([cav_x - 2 * fit, cav_y - 2 * fit, lip_h]);
                    translate([wall + fit + lip_w, wall + fit + lip_w, -1])
                        cube([cav_x - 2 * fit - 2 * lip_w, cav_y - 2 * fit - 2 * lip_w, lip_h + 2]);
                }
        }
        // viti M2,5 x 6 nei distanziali alti (coordinate specchiate: il coperchio si stampa rovesciato)
        for (h = holes) translate([ox + h[0], ext_y - (oy + h[1]), -1]) cylinder(d = screw_clear, h = lid_t + lip_h + 2);
        // feritoie sopra i sei rele': la colonna va da x 28,3 a 56,9 e da y 15,6 a 53,0
        for (i = [0 : 6])
            translate([ox + 24 + i * 4.6, ext_y - (oy + 43), -1]) cube([2.4, 26, lid_t + 2]);
    }
}

// ---------------------------------------------------------------- controllo visivo
module assembly() {
    tray();
    // Raspberry Pi e prese (alte: USB 16, Ethernet 13,5, HDMI 6,5, audio 6)
    color("green", 0.6) translate([ox, oy, z_pi_bot]) cube([pi_w, pi_d, pi_t]);
    color("silver", 0.8) {
        translate([ox + 10.6 - 4, oy - 1, z_pi_top]) cube([8, 6, 3]);
        translate([ox + 32 - 7.5, oy, z_pi_top]) cube([15, 11.5, 6.5]);
        translate([ox + 53.5, oy - 2, z_pi_top + 3]) rotate([-90, 0, 0]) cylinder(d = 6, h = 14);
        for (cy = [9, 27]) translate([ox + 70, oy + cy - 6.5, z_pi_top]) cube([17, 13, 16]);
        translate([ox + 66, oy + 45.75 - 8, z_pi_top]) cube([21, 16, 13.5]);
        translate([ox + 7, oy + 50.5, z_pi_top]) cube([51, 5, 2.5]);   // pin header del Pi
    }
    // distanziali
    color("gold") for (h = holes) {
        translate([ox + h[0], oy + h[1], z_pi_top]) cylinder(d = 5, h = standoff_low, $fn = 6);
        translate([ox + h[0], oy + h[1], z_hat_top]) cylinder(d = 5, h = standoff_high, $fn = 6);
    }
    // HAT e componenti, rettangoli d'ingombro dalla scheda KiCad (coordinate KiCad, y rovesciata)
    color("darkgreen", 0.7) translate([ox, oy, z_hat_bot]) cube([pcb_w, pi_d, pcb_t]);
    color("black", 0.8) hat_box(6.56, 58.44, 0.43, 6.56, z_pi_top + 2.5, z_hat_bot);   // J1 sotto
    color("orange", 0.8) {                                                             // sei rele' 34.51
        for (i = [0 : 5])
            hat_box(23.29, 51.88, 7.24 + i * 6.35, 12.83 + i * 6.35, z_hat_top, z_hat_top + 11.5);
    }
    color("royalblue", 0.8) {
        // J2-J5 in basso, J6/J8/J9 sul bordo destro, J7 e J10 a sinistra
        for (r = [[8.64, 20.22], [20.32, 31.91], [32.0, 43.59], [43.69, 55.28]])
            hat_box(r[0], r[1], 46.96, 55.86, z_hat_top, z_hat_top + 10);
        hat_box(55.64, 64.54, 6.96, 23.55, z_hat_top, z_hat_top + 10);   // J6 sonda
        hat_box(55.64, 64.54, 24.41, 36.0, z_hat_top, z_hat_top + 10);   // J8 AUX 1
        hat_box(55.64, 64.54, 37.11, 48.7, z_hat_top, z_hat_top + 10);   // J9 AUX 2
        hat_box(0.2, 9.11, 7.07, 38.66, z_hat_top, z_hat_top + 10);      // J7 comando
    }
    color("red", 0.8) hat_box(0.19, 4.31, 38.99, 48.69, z_hat_top, z_hat_top + 8.5);   // J10 Dupont
    color("black") {
        hat_box(12.6, 22.42, 13.11, 36.56, z_hat_top, z_hat_top + 4.5);                    // U1
        translate([ox + 7.85, oy + pi_d - 43.4, z_hat_top]) cylinder(d = 6.3, h = 12);     // C1
    }
}

module hat_box(x0, x1, y0, y1, z0, z1) {
    translate([ox + x0, oy + pi_d - y1, z0]) cube([x1 - x0, y1 - y0, z1 - z0]);
}

module rounded_box(w, d, h, r) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

if (part == "tray") tray();
else if (part == "lid") lid();
else assembly();
