const fs = require("node:fs");
const path = require("node:path");
const { Resvg } = require("@resvg/resvg-js");

const target = process.argv[2];
if (!target) throw Error("Supply an output directory.");
const packages = path.join(__dirname, "node_modules");
const packs = [
  ["tabler", "@tabler/icons", "icons/outline"],
  ["material", "@mdi/svg", "svg"],
];
for (const [name, pkg, subdir] of packs) {
  if (process.argv[3] && process.argv[3] !== name) continue;
  const root = path.join(packages, pkg);
  const source = path.join(root, subdir);
  const destination = path.join(target, name);
  fs.mkdirSync(destination, { recursive: true });
  const license = fs.readdirSync(root).find(file => /^license(\.|$)/i.test(file));
  if (!license) throw Error("Missing upstream license for " + pkg);
  fs.copyFileSync(path.join(root, license), path.join(destination, "LICENSE"));
  for (const file of fs.readdirSync(source).filter(file => file.endsWith(".svg"))) {
    const svg = fs.readFileSync(path.join(source, file), "utf8");
    const renderer = new Resvg(svg, { fitTo: { mode: "width", value: 96 }, font: {loadSystemFonts:false} });
    fs.writeFileSync(path.join(destination, file.replace(/\.svg$/, ".png")), renderer.render().asPng());
  }
}

if (!process.argv[3] || process.argv[3] === "devicon") {
  const root = process.argv[4] || path.join(packages, "devicon");
  const destination = path.join(target, "devicon");
  fs.mkdirSync(destination, {recursive:true});
  fs.copyFileSync(path.join(root,"LICENSE"),path.join(destination,"LICENSE"));
  for (const name of fs.readdirSync(path.join(root,"icons"))) {
    const folder = path.join(root,"icons",name);
    if (!fs.statSync(folder).isDirectory()) continue;
    const files = fs.readdirSync(folder);
    const icon = ["original", "plain", "line"].map(style=>name+"-"+style+".svg").find(file=>files.includes(file));
    if (!icon) continue;
    const svg = fs.readFileSync(path.join(folder,icon),"utf8");
    const renderer = new Resvg(svg,{fitTo:{mode:"width",value:96},font:{loadSystemFonts:false}});
    fs.writeFileSync(path.join(destination,name+".png"),renderer.render().asPng());
  }
}
