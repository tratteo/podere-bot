// Case per modulo ESP32 52 x 28 (variante con fori), nodo sonda DS18B20
//
//   openscad -o esp32-sensor-tray.stl --export-format binstl -D 'part="tray"' esp32-sensor-case.scad
//   openscad -o esp32-sensor-lid.stl  --export-format binstl -D 'part="lid"'  esp32-sensor-case.scad
//   part="assembly" mostra il modulo e i distanziali dentro il case.
//
// Riferimento: origine nell'angolo esterno del corpo, x lungo i 52 mm del modulo,
// y lungo i 28 mm, z dal piano d'appoggio. Il modulo entra con l'USB-C verso +x,
// la sonda esce dal lato -x.
//
// Fissaggio: quattro distanziali M2,5 x 10 femmina-femmina del kit in nylon, uno per
// foro del PCB, appoggiati in quattro sedi sul fondo; quattro viti M2,5 x 6 dall'alto
// tengono la scheda. La scheda sta 9,5 mm sopra il fondo interno (10 di distanziale meno
// 0,5 di sede), quindi i pin maschi interi (8,5 mm) non toccano.
//
// I fori del PCB sono a hole_dx x hole_dy: vanno misurati sulla scheda vera.
// Attenzione: con i pin maschi saldati, il distanziale del foro d'angolo cade sul
// primo pin; in quel caso vanno tolti i pin vicini ai fori o usata la variante a culla.

$fn = 64;
part = "tray"; // [tray, lid, loaded, assembly]

// ---------------------------------------------------------------- modulo
pcb_w = 52;
pcb_d = 28;
pcb_t = 1.6;
usb_overhang = 1.5;   // connettore USB-C oltre il bordo della scheda
usb_h = 3.2;          // altezza del connettore sopra il piano della scheda
hole_dx = 47;         // distanza fra i centri dei fori lungo x (2,5 mm dai bordi)
hole_dy = 23;         // distanza fra i centri dei fori lungo y

// ---------------------------------------------------------------- gioco interno
play_x0 = 2.0;                   // lato sonda (-x): tiene la sede del distanziale lontana dalla parete
play_x1 = usb_overhang + 0.5;    // lato USB-C: 0,5 mm fra connettore e parete, la spina arriva in fondo
play_y = 4.0;                    // contiene le colonne delle viti e lascia passare la scheda
above = 6.0;          // componenti sopra (modulo ESP32 ~3,2, elettrolitici ~5)

// ---------------------------------------------------------------- distanziali e viti (kit M2,5)
standoff_h = 10;      // femmina-femmina M2,5 x 10 sotto la scheda
standoff_hex = 5.5;   // chiave del distanziale in nylon
seat_d = 7.0;         // sede del piede del distanziale nel fondo (6,06 fra i lati piani)
seat_h = 0.5;
screw_clear = 3.0;    // passaggio M2,5 nel coperchio: in resina i fori escono fino a 0,3 piu' stretti
screw_pilot = 2.1;    // foro nelle colonne del coperchio

// ---------------------------------------------------------------- case
wall = 2.0;
floor_t = 2.0;
lid_t = 2.8;
corner_r = 5.0;
post_r = 2.3;
post_x = 14;
post_y = 3.1;
probe_d = 5.0;        // cavo sonda
probe_z = 7.0;
zip_post_h = 6.5;     // colonnine per la fascetta del cavo
ear_l = 12;
ear_w = 10;
ear_t = 2.5;
ear_hole = 4.5;       // M4: in resina il foro si restringe, 4,2 non basta

// ---------------------------------------------------------------- quote derivate
cav_x = play_x0 + pcb_w + play_x1;
cav_y = pcb_d + 2 * play_y;
ext_x = cav_x + 2 * wall;
ext_y = cav_y + 2 * wall;

z_pcb_bot = floor_t - seat_h + standoff_h;
z_pcb_top = z_pcb_bot + pcb_t;
z_top = z_pcb_top + above;
total_h = z_top + lid_t;

bx0 = wall + play_x0;
by0 = wall + play_y;
bx1 = bx0 + pcb_w;
by1 = by0 + pcb_d;

function hole_pos() = [
    for (x = [bx0 + (pcb_w - hole_dx) / 2, bx1 - (pcb_w - hole_dx) / 2], y = [
        by0 + (pcb_d - hole_dy) / 2,
        by1 - (pcb_d - hole_dy) / 2,
    ]) [x, y]
];

echo("esterno", ext_x, ext_y, total_h);
echo("cavita'", cav_x, cav_y, z_top - floor_t);
echo("modulo", [bx0, by0, z_pcb_bot], [bx1, by1, z_pcb_top]);
echo("fori", hole_pos());
echo("sotto la scheda", z_pcb_bot - floor_t);

module rounded_box(w, d, h, r) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

// ---------------------------------------------------------------- corpo
module tray() {
    difference() {
        union() {
            difference() {
                rounded_box(ext_x, ext_y, z_top, corner_r);
                translate([wall, wall, floor_t]) rounded_box(cav_x, cav_y, z_top, corner_r - wall);
            }
            posts();
            cable_posts();
            probe_collar();
            ears();
        }
        usb_slot();
        probe_hole();
        for (p = hole_pos()) translate([p[0], p[1], floor_t - seat_h]) cylinder(d = seat_d, h = seat_h + 1, $fn = 6);
        for (p = post_pos()) translate([p[0], p[1], z_top - 6]) cylinder(d = screw_pilot, h = 8);
    }
}

function post_pos() = [
    for (x = [post_x, ext_x - post_x], y = [post_y, ext_y - post_y]) [x, y]
];

// quattro colonne delle viti, appoggiate alle pareti lunghe
module posts() {
    for (p = post_pos()) translate([p[0], p[1], floor_t - 0.2]) cylinder(r = post_r, h = z_top - floor_t + 0.2);
}

// due colonnine per la fascetta che trattiene il cavo della sonda
module cable_posts() {
    for (y = [ext_y / 2 - 5, ext_y / 2 + 3]) translate([7, y, floor_t - 0.2]) cube([2, 2, zip_post_h + 0.2]);
}

// due alette a pavimento per il fissaggio a muro, fori da 4,2
module ears() {
    for (x = [10, ext_x - 22]) translate([x, -ear_w, 0]) difference() {
        cube([ear_l, ear_w + 0.01, ear_t]);
        translate([ear_l / 2, ear_w / 2, -1]) cylinder(d = ear_hole, h = ear_t + 2);
    }
}

// tacca USB-C sul lato +x, aperta verso l'alto e chiusa dal coperchio: una finestra di
// 11 x 4,5 non lascia passare l'overmold della spina (circa 12,4 x 6,5), che si fermerebbe
// sulla faccia esterna lasciando il connettore 2 mm fuori. La tacca arriva sotto il
// connettore (z 11,2) e sale oltre il bordo, cosi' la spina entra fino in fondo.
module usb_slot() {
    translate([ext_x - wall - 1, ext_y / 2 - 7, z_pcb_top - 1.9]) cube([wall + 2, 14, z_top - z_pcb_top + 2.9]);
}

// collare esterno per la colla a caldo sul cavo sonda
module probe_collar() {
    translate([-1.5, ext_y / 2, probe_z]) rotate([0, 90, 0]) cylinder(d = probe_d + 3, h = 2);
}

// uscita del cavo sonda sul lato -x
module probe_hole() {
    translate([-2, ext_y / 2, probe_z]) rotate([0, 90, 0]) cylinder(d = probe_d, h = wall + 3);
}

// ---------------------------------------------------------------- calotta
// Niente sede per la testa: la testa appoggia sulla faccia esterna. Un incasso da 5 mm
// lasciava 0,6 mm fra bordo incasso e bordo coperchio, che JLC3DP segnala come parete sottile.
module lid() {
    difference() {
        rounded_box(ext_x, ext_y, lid_t, corner_r);
        for (p = post_pos()) translate([p[0], p[1], -1]) cylinder(d = screw_clear, h = lid_t + 2);
    }
}

// ---------------------------------------------------------------- controllo visivo
module loaded() {
    tray();
    // distanziali in nylon nelle sedi del fondo
    color("black") for (p = hole_pos())
        translate([p[0], p[1], z_pcb_bot - standoff_h]) cylinder(d = standoff_hex / cos(30), h = standoff_h, $fn = 6);
    // modulo
    color("green") translate([bx0, by0, z_pcb_bot]) cube([pcb_w, pcb_d, pcb_t]);
    // modulo ESP32 e connettore USB-C
    color("gray", 0.9) translate([bx0 + 8, by0 + 5, z_pcb_top]) cube([25, 18, 3.2]);
    color("gold") translate([bx1, ext_y / 2 - 4.8, z_pcb_bot + 1]) cube([usb_overhang, 9.6, usb_h]);
    // pin maschi sotto il modulo
    color("gold") for (y = [by0 + 2.5, by1 - 2.5]) translate([bx0 + 3, y, z_pcb_bot - 6]) cube([pcb_w - 6, 2.5, 6]);
    // cavo sonda
    color("white", 0.8) translate([-6, ext_y / 2, probe_z]) rotate([0, 90, 0]) cylinder(d = probe_d - 0.6, h = 30);
}

module assembly() {
    loaded();
    color("orange", 0.7) translate([0, 0, z_top]) lid();
}

if (part == "tray") tray();
else if (part == "lid") lid();
else if (part == "loaded") loaded();
else assembly();

