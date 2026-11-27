export const WEEKDAYS = [
  'Domenica',
  'Lunedì',
  'Martedì',
  'Mercoledì',
  'Giovedì',
  'Venerdì',
  'Sabato',
];

export const WEEKDAYS_SHORT = ['Dom', 'Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab'];

export function toISODate(date: Date) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function todayISO() {
  return toISODate(new Date());
}

export function parseISODate(value: string) {
  return new Date(`${value}T12:00:00`);
}

export function addDays(value: string, days: number) {
  const d = parseISODate(value);
  d.setDate(d.getDate() + days);
  return toISODate(d);
}

export function startOfMonth(value: string) {
  const d = parseISODate(value);
  return toISODate(new Date(d.getFullYear(), d.getMonth(), 1));
}

export function endOfMonth(value: string) {
  const d = parseISODate(value);
  return toISODate(new Date(d.getFullYear(), d.getMonth() + 1, 0));
}

export function formatLongDate(value: string) {
  return new Intl.DateTimeFormat('it-IT', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  }).format(parseISODate(value));
}

export function formatFullDate(value: string) {
  return new Intl.DateTimeFormat('it-IT', {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(parseISODate(value));
}

export function formatMonth(value: string) {
  const label = new Intl.DateTimeFormat('it-IT', {
    month: 'long',
    year: 'numeric',
  }).format(parseISODate(`${value.slice(0, 7)}-01`));
  return label.charAt(0).toUpperCase() + label.slice(1);
}

export function formatTime(value: string) {
  return value.slice(0, 5);
}

export function minutesOf(time: string) {
  const [h, m] = time.split(':').map(Number);
  return h * 60 + m;
}

export function sumGuests(list: { guests: number }[]) {
  return list.reduce((total, item) => total + item.guests, 0);
}

export function monthMatrix(monthAnchor: string): string[] {
  const first = parseISODate(startOfMonth(monthAnchor));
  const offset = first.getDay();
  const start = new Date(first);
  start.setDate(start.getDate() - offset);
  const cells: string[] = [];
  for (let i = 0; i < 42; i += 1) {
    const d = new Date(start);
    d.setDate(start.getDate() + i);
    cells.push(toISODate(d));
  }
  return cells;
}

export function isSameMonth(value: string, anchor: string) {
  return value.slice(0, 7) === anchor.slice(0, 7);
}

export function downloadCalendarInvite(input: {
  code: string;
  date: string;
  time: string;
  name: string;
  guests: number;
  restaurant: string;
  address: string;
}) {
  const start = parseISODate(input.date);
  const [h, m] = input.time.split(':').map(Number);
  start.setHours(h, m, 0, 0);
  const end = new Date(start.getTime() + 2 * 60 * 60 * 1000);

  const stamp = (d: Date) =>
    d.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');

  const ics = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Pennapp//Prenotazioni//IT',
    'BEGIN:VEVENT',
    `UID:${input.code}@pennapp`,
    `DTSTAMP:${stamp(new Date())}`,
    `DTSTART:${stamp(start)}`,
    `DTEND:${stamp(end)}`,
    `SUMMARY:Tavolo per ${input.guests} · ${input.restaurant}`,
    `DESCRIPTION:Prenotazione ${input.code} a nome ${input.name}.`,
    `LOCATION:${input.address.replace(/,/g, '\\,')}`,
    'END:VEVENT',
    'END:VCALENDAR',
  ].join('\r\n');

  const blob = new Blob([ics], { type: 'text/calendar;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `prenotazione-${input.code}.ics`;
  link.click();
  URL.revokeObjectURL(url);
}
