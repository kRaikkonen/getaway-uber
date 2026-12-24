// The pink-slip version of every car that has no rival among the six of the ladder: who drives it, its colour, wheels, art and body kit.
// Its livery is "slip:<model>", which is also its name in a save. The kit is wideBody.ts's, fitted to the car as the bake measured it.
import { MORE } from './more.ts';

export interface Slip { name: string; title: [string, string]; paint: number; rim: string; art: number; a: string; b: string; no: string; plate: string }
const S = (name: string, zh: string, en: string, paint: number, rim: string, art: number, a: string, b: string, no: string, plate: string): Slip => ({ name, title: [zh, en], paint, rim, art, a, b, no, plate });
const ALL: Record<string, Slip> = {
  s4: S('ORSON', '不要 V6 的人', 'V8 or Nothing', 0x3d4f63, 'y9.silver', 0, '#d9dde0', '#b5121b', '44', 'V8 ONLY'),
  m5: S('DUKE', '两吨半的拳头', 'Heavy Hands', 0x4a1230, 'dub.copper', 4, '#d6a05a', '#f0e8dc', '90', 'HVY DTY'),
  explorerpd: S('BRICK', '退役警探', 'Retired Detective', 0x1b2a22, 'truck.black', 5, '#e2b53a', '#f1f1ee', '86', 'EX KOP'),
  chargerpd: S('HANK', '开除的骑警', 'Fired Trooper', 0x101113, 'star6.gunmetal', 1, '#d8341f', '#f1f1ee', '68', 'FIRED'),
  crownvic: S('WALT', '夜班老司机', 'Night Shift', 0xe4d9bd, 'dish3.chrome', 3, '#7a1f1a', '#1a1a1c', '11', 'OLD L4W'),
  tahoepd: S('BISON', '路障本人', 'The Roadblock', 0x5b4a34, 'truck.bronze', 5, '#101113', '#e8dcc0', '55', 'BIG L4W'),
  m3e30: S('FELIX', '方盒子信徒', 'Box Worshipper', 0xf1efe8, 'bbs.gold', 2, '#1d4fa0', '#c21f2c', '30', 'BOX 30'),
  m3e46: S('NOAH', '八千转诗人', 'Eight Grand Poet', 0xd6a800, 'y7.champagne', 0, '#15161a', '#f3f3ef', '46', 'CSL ISH'),
  m3e92: S('VINCE', '最后的 V8', 'Last of the V8s', 0xb8231c, 'y5.gunmetal', 1, '#15161a', '#f3f3ef', '92', 'S65 LUV'),
  m3g80: S('GRANT', '大鼻孔', 'Big Nostrils', 0x7b55c4, 'shard.cut', 4, '#0f1013', '#d7f23c', '80', 'GRILLED'),
  m3g81: S('PAPA', '接娃赛车手', 'School Run Racer', 0x2d6f73, 'weave.gold', 0, '#f0c14b', '#101114', '81', 'DAD W4G'),
  m2g87: S('ZOE', '短轴距疯子', 'Short Wheelbase', 0xe85a1a, 'y7.white', 1, '#101114', '#f4f4f0', '87', 'SH0RTY'),
  m4f82: S('CRUZ', '烧胎艺术家', 'Tyre Smoker', 0x9fb7c9, 'blade.cut', 4, '#e0218a', '#101114', '82', 'SM0KE M'),
  e36: S('TOLYA', '漂移学徒', 'Drift Student', 0x3aa36b, 'star.white', 3, '#f4f4f0', '#e0218a', '36', 'SIDEWYS'),
  m5e39: S('ANTON', '西装暴徒', 'Suited Thug', 0x23262b, 'bbs.silver', 0, '#a8adb3', '#8b1a1f', '39', 'SU1TED'),
  i8: S('IRIS', '静音杀手', 'Silent Type', 0xe9edf0, 'bolt.blue', 2, '#19a8e0', '#101114', '08', 'SH H HH'),
  x5: S('MAMA K', '校门口霸主', 'Queen of the Kerb', 0x5d1f2c, 'double.gunmetal', 5, '#e9d7bd', '#101114', '05', 'KURB Q'),
  rs4b7: S('OTTO', '高转老派', 'Old School Revs', 0xd9d6cd, 'fourteen.silver', 2, '#c21f2c', '#15161a', '70', 'B7 K1NG'),
  rs4b9: S('LENA', '雪地快递', 'Snow Courier', 0x7ea0a8, 'crown.black', 4, '#f3f3ef', '#d8341f', '49', 'SN0 DAY'),
  rs5: S('MAGNUS', '溜背绅士', 'Fastback Gent', 0x6a1f8a, 'under.champagne', 0, '#e3c36a', '#f3f3ef', '50', 'SL0PED'),
  rs5b10: S('LENNOX', '插电叛徒', 'Plug-in Traitor', 0xb7f000, 'turbo.black', 4, '#101114', '#f4f4f0', '10', 'PLUGD 1N'),
  rs7: S('DIETER', '六百匹管家', 'The Butler', 0xc9ccce, 'shard.gunmetal', 1, '#1a1b1f', '#d8341f', '77', 'BUTLR'),
  rs3: S('PENNY', '五缸歌手', 'Five Cylinder Choir', 0xe3d200, 'y5.black', 3, '#101114', '#f3f3ef', '35', '1 2453'),
  ttrs: S('MIA', '弹射按钮', 'Launch Button', 0xd12a5c, 'swirl.white', 2, '#f4f4f0', '#101114', '25', 'LAUNCH'),
  r8: S('NICO', 'V10 主唱', 'Lead Vocals', 0x18191c, 'lock.gold', 1, '#e3a21a', '#f3f3ef', '10', 'V10 SNG'),
  q5: S('MR. LEE', '隐形人', 'Nobody Special', 0x8d9aa3, 'aero.gunmetal', 0, '#2b3036', '#e2b53a', '15', 'N0 BODY'),
  rsq8: S('BORIS', '坦克手', 'Tank Commander', 0x4c5a35, 'rotor.black', 5, '#e8e2cf', '#d8341f', '88', 'T4NK'),
  c63s: S('TREY', '油门转向', 'Throttle Steer', 0x1fa0a8, 'twist5.black', 1, '#101114', '#f3f3ef', '63', 'S1DEWAY'),
  gtr_pro: S('KASPAR', '赛道逃兵', 'Track Deserter', 0xe5e7e6, 'ten.red', 2, '#2f9e3a', '#101114', '09', 'N0 PITS'),
  sl63: S('BIANCA', '敞篷风暴', 'Top Down', 0xc7a27c, 'triple.silver', 0, '#5a1220', '#f4efe6', '64', 'N0 R00F'),
  g63: S('TITO', '会跑的砖', 'Fast Brick', 0xb9b39f, 'dub.black', 5, '#15161a', '#c21f2c', '06', 'BR1CK'),
  s580: S('SIR ELI', '后排老板', 'Back Seat Boss', 0x2b1c3a, 'drill.chrome', 0, '#d7bf8a', '#d7bf8a', '58', 'MY L0RD'),
  e320: S('OMAR', '百万英里', 'Million Miles', 0xc8b25a, 'slots.chrome', 3, '#22252a', '#f3f3ef', '32', '1M M1LE'),
  gle63: S('ROXY', '溜背重拳', 'Sloped Punch', 0xe7e5df, 'blade.bronze', 4, '#7a1f2c', '#15161a', '61', 'P0W WOW'),
  cls53: S('HUGO', '四门花花公子', 'Four Door Playboy', 0x14506e, 'fan.silver', 0, '#e8e2d2', '#e3a21a', '53', 'SM00TH'),
  supra4: S('KENJI', '千匹传说', 'Thousand Horse Myth', 0xf0f0ec, 'six.gunmetal', 4, '#e5531a', '#1c4fa3', '02', '2JZ N0'),
  supra5: S('AYA', '短尾狐', 'Short Tailed Fox', 0x2a2d33, 'step.bronze', 1, '#e8772a', '#f3f3ef', '51', 'F0X'),
  gr86: S('HARU', '山路送货员', 'Mountain Delivery', 0xf2f2ee, 'weave.black', 2, '#17181b', '#d0202a', '86', 'T0FU'),
  gryaris: S('AINO', '林道公主', 'Princess of Gravel', 0xc4161c, 'fourteen.white', 3, '#f4f4f0', '#101114', '04', 'FLT 0UT'),
  camry: S('DOUG', '五星司机', 'Five Star Driver', 0x1c5fa8, 'fan.white', 4, '#f3f3ef', '#c7f000', '12', '5 STAR'),
  rav4: S('KAREN', '停车场女王', 'Car Park Queen', 0xe28aa8, 'aero.white', 5, '#f6f3ee', '#6b2140', '24', 'M4N4GER'),
  chaser: S('TAKA', '四门漂移', 'Four Door Drift', 0x5b2f8f, 'star6.chrome', 1, '#f1f1ee', '#19c0d0', '100', 'JZX'),
  prius: S('SAGE', '省油的恶魔', 'Eco Demon', 0x2fae5a, 'drill.white', 4, '#f4f4f0', '#101114', '00', 'N0 G4S'),
  ek9: S('RIKU', 'VTEC 传教士', 'VTEC Preacher', 0xf2c400, 'tri.white', 3, '#c21f2c', '#101114', '09', 'V TEC'),
  s2000: S('JUNE', '九千转', 'Nine Thousand', 0xf3f3ef, 'twist5.bronze', 1, '#d0202a', '#15161a', '20', '9K RPM'),
  nsxr: S('MARCO', '手术刀', 'The Scalpel', 0xc8161d, 'swirl.gold', 0, '#f4f4f0', '#101114', '27', 'SC4LPEL'),
  accord: S('PHIL', '会计部的', 'From Accounting', 0x6f7f4a, 'slots.gold', 3, '#f1ead8', '#15161a', '40', '4UDIT'),
  dc2: S('EMI', '前驱之神', 'Front Drive Deity', 0x1f63b8, 'ten.white', 2, '#f4f4f0', '#d0202a', '96', 'PULL ME'),
  r34: S('SHIN', '午夜紫', 'Midnight Purple', 0x35205e, 'six.gold', 1, '#c9a45c', '#e9e6f2', '34', 'M1DNITE'),
  r35: S('GOJI', '瞬移', 'Teleporter', 0x8f9498, 'under.bronze', 4, '#c21f2c', '#101114', '35', 'G0J1RA'),
  z34: S('LUNA', '长鼻子月亮', 'Long Nose Moon', 0x20242c, 'crown.purple', 0, '#e8c53a', '#f3f3ef', '26', 'ZZZZ'),
  r32: S('GEN', '改规则的人', 'Rule Changer', 0xd7d9da, 'eight.black', 2, '#2446a0', '#c21f2c', '32', 'BANNED'),
  s13: S('YUKI', '教科书第一页', 'Page One', 0xe9a3bb, 'dish3.gold', 3, '#7b3fa0', '#f4f4f0', '13', 'P4GE 1'),
};
/** Those whose car is in the game. */
export const SLIPS: Record<string, Slip> = Object.fromEntries(Object.entries(ALL).filter(([m]) => m === 's4' || m === 'm5' || MORE[m]));
/** 'cop:<model>': the same kit under the force's own colours, off the impound lot. */
export const isCop = (livery: string) => livery.startsWith('cop:');
export const slipModel = (livery: string) => (livery.startsWith('slip:') ? livery.slice(5) : isCop(livery) ? livery.slice(4) : '');
export const slipOf = (livery: string): Slip | undefined => ALL[slipModel(livery)];
/** c coupe s saloon w estate h hatch u SUV */
export const bodyKind = (m: string) => MORE[m]?.body ?? 's';
