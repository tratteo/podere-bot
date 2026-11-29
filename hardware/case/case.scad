// PodereBot IO - case parametrico
// Corpo e coperchio in due file, come li vuole la stampa.
//   openscad -o tray.stl -D 'part="tray"' case.scad
//   openscad -o lid.stl  -D 'part="lid"'  case.scad
//
// Montaggio: 4 viti M2,5 dal fondo passano nel Raspberry, 4 distanziali da 11 mm
// tra Pi e scheda, 4 viti dall'alto chiudono la scheda. Il case non regge nulla:
// reggono i distanziali, il case fa da contenitore e da guida.

$fn = 64;
part = "tray";

// --- scheda HAT (65 x 56, fori 58 x 49 a 3,5 dal bordo)
pcb_w = 65;
pcb_d = 56;
pcb_t = 1.6;

// --- Raspberry Pi 3 B+ (85 x 56, stessi fori della HAT)
pi_w = 85;
pi_d = 56;
pi_t = 1.6;

// --- impilamento
standoff_h = 11;
relay_h = 10.6;
term_h = 10.0;

// --- fori
hole_dx = 58;
hole_dy = 49;
hole_inset = 3.5;
screw_clear = 2.7;   // passaggio vite M2,5

// --- case
wall = 2.0;
floor_t = 2.4;
play = 2.2;

pi_x0 = wall + play;          // la HAT condivide l'origine del Pi
pi_y0 = wall + play;
pcb_z = floor_t + pi_t + standoff_h;

cav_x = pi_w + 2 * play;
cav_y = pi_d + 2 * play;
cav_z = pcb_z + pcb_t + relay_h + 4;

ext_x = cav_x + 2 * wall;
ext_y = cav_y + 2 * wall;
ext_z = cav_z + floor_t;

module tray() {
    difference() {
        union() {
            difference() {
                rounded_box(ext_x, ext_y, ext_z, 3);
                translate([wall, wall, floor_t])
                    cube([cav_x, cav_y, cav_z + 1]);
            }
            // quattro appoggi bassi: tengono il Pi staccato dal fondo
            bosses();
            wall_ears();
        }
        // fori passanti delle viti, dal fondo
        holes_through();
        // finestra dei morsetti J2-J5, lato lungo dove stanno davvero
        translate([pi_x0 + 5.6, ext_y - wall - 1, pcb_z - 3])
            cube([48.6, wall + 2, term_h + 6]);
        // Ethernet e USB, stesso lato ma oltre il bordo della scheda
        translate([pi_x0 + 63, ext_y - wall - 1, floor_t + 2])
            cube([21, wall + 2, 15]);
        // micro-USB e HDMI sul lato corto
        translate([-1, pi_y0 + 44, floor_t + 2])
            cube([wall + 2, 26, 15]);
        // feritoie sul lato lungo opposto
        for (i = [0 : 5])
            translate([pi_x0 + 12 + i * 8, -1, floor_t + 9])
                cube([3, wall + 2, 17]);
        // sede del coperchio
        translate([wall / 2, wall / 2, ext_z - 2.4])
            cube([cav_x + wall, cav_y + wall, 2.6]);
    }
}

module bosses() {
    for (sx = [0, 1], sy = [0, 1])
        translate([pi_x0 + hole_inset + sx * hole_dx, pi_y0 + hole_inset + sy * hole_dy, floor_t])
            difference() {
                cylinder(d = 6.5, h = 2.2);
                translate([0, 0, -1]) cylinder(d = screw_clear, h = 6);
            }
}

module holes_through() {
    for (sx = [0, 1], sy = [0, 1])
        translate([pi_x0 + hole_inset + sx * hole_dx, pi_y0 + hole_inset + sy * hole_dy, -1])
            cylinder(d = screw_clear, h = floor_t + 4);
}

module wall_ears() {
    for (sx = [0, 1])
        translate([sx * ext_x - 2, ext_y / 2 - 8, ext_z / 2 - 6])
            difference() {
                cube([4, 16, 12]);
                translate([-1, 8, 6]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 6);
            }
}

module lid() {
    difference() {
        union() {
            rounded_box(ext_x, ext_y, wall + 1.2, 3);
            translate([wall, wall, -2.4]) cube([cav_x, cav_y, 2.4]);
        }
        for (sx = [0, 1], sy = [0, 1])
            translate([pi_x0 + hole_inset + sx * hole_dx, pi_y0 + hole_inset + sy * hole_dy, -3])
                cylinder(d = 3.2, h = 8);
        for (i = [0 : 7])
            translate([ext_x / 2 - 28 + i * 8, ext_y / 2 - 12, -1])
                cube([3, 24, wall + 4]);
    }
}

module rounded_box(w, d, h, r) {
    hull() {
        for (x = [r, w - r], y = [r, d - r])
            translate([x, y, 0]) cylinder(r = r, h = h);
    }
}

if (part == "tray") tray();
else lid();
