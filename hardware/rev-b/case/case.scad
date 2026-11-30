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
standoff_high = 15;   // M-F fra HAT e coperchio: componente piu' alto ~11,5 mm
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

function hat(px, py) = [px, pi_d - py];   // coordinate KiCad della HAT -> riferimento del Pi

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

// lato y = 0: micro-USB, HDMI, audio sul Pi; morsetti J2-J5 e cavo sonda J6 sopra
module front_cuts() {
    // micro-USB (x 10,6) e HDMI (x 32): finestre per la spina, non solo per la presa
    port_y(10.6, 12, z_pi_top - 2.5, z_pi_top + 5.5);
    port_y(32.0, 22, z_pi_top - 2.75, z_pi_top + 9.25);
    // audio (x 53,5), foro tondo per lo spinotto
    translate([ox + 53.5, -1, z_pi_top + 3]) rotate([-90, 0, 0]) cylinder(d = 9, h = wall + 2);
    // finestra dei morsetti J2-J5: x da 6,6 a 53,7 sulla HAT, con un millimetro di margine
    translate([ox + 5.6, -1, z_hat_top - 0.5]) cube([49.1, wall + 2, 12.5]);
    // cavo della sonda J6, oltre il bordo della HAT, sopra le prese USB
    translate([ox + 74, -1, z_hat_top + 8]) rotate([-90, 0, 0]) cylinder(d = cable_d, h = wall + 2);
}

// lato x = 85: 2 x 2 USB (y 9 e 27, alte 16 mm) ed Ethernet (y 45,75, alta 13,5 mm)
module right_cuts() {
    translate([ext_x - wall - 1, oy + 1.5, z_pi_top - 0.5]) cube([wall + 2, 34, 17]);
    translate([ext_x - wall - 1, oy + 37, z_pi_top - 0.5]) cube([wall + 2, 17.5, 15]);
}

// lato x = 0: micro-SD sotto il Pi e cavo di comando J7
module left_cuts() {
    translate([-1, oy + 28 - 7.5, floor_t + 0.5]) cube([wall + 2, 15, z_pi_top + 1 - floor_t - 0.5]);
    // J7 occupa y da 9,4 a 40,9 nel riferimento del Pi: il cavo entra a meta'
    translate([-1, oy + 25, z_hat_top + 6]) rotate([0, 90, 0]) cylinder(d = cable_d, h = wall + 2);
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
            }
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
        // feritoie sopra i rel├¿
        for (i = [0 : 6])
            translate([ox + 12 + i * 6, ext_y - (oy + 40), -1]) cube([3, 22, lid_t + 2]);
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
    // HAT e componenti, rettangoli d'ingombro dalla scheda KiCad
    color("darkgreen", 0.7) translate([ox, oy, z_hat_bot]) cube([pcb_w, pi_d, pcb_t]);
    color("black", 0.8) hat_box(6.58, 58.43, 0.43, 6.56, z_pi_top + 2.5, z_hat_bot);           // J1 sotto
    color("orange", 0.8) {
        for (r = [[10.04, 30.96, 11.59, 22.23], [31.37, 52.29, 11.59, 22.23], [9.91, 30.83, 25.67, 36.30], [31.5, 52.42, 25.67, 36.30]])
            hat_box(r[0], r[1], r[2], r[3], z_hat_top, z_hat_top + 10.7);
    }
    color("royalblue", 0.8) {
        for (r = [[6.62, 18.17], [18.56, 30.11], [30.24, 41.79], [42.18, 53.73]])
            hat_box(r[0], r[1], 46.98, 56.10, z_hat_top, z_hat_top + 10);
        hat_box(55.66, 64.78, 32.38, 48.93, z_hat_top, z_hat_top + 10);   // J6
        hat_box(0.29, 9.40, 15.10, 46.65, z_hat_top, z_hat_top + 10);     // J7
    }
    color("black") {
        hat_box(54.78, 64.56, 8.05, 31.46, z_hat_top, z_hat_top + 4.5);   // U1
        translate([ox + 6.57, oy + pi_d - 11.12, z_hat_top]) cylinder(d = 6.3, h = 11.5);   // C1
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
