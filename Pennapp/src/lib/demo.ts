import { addDays, minutesOf, todayISO } from './dates';
import type {
  Availability,
  Booking,
  BookingInput,
  BookingStatus,
  PublicBookingResult,
  PublicConfig,
  Settings,
} from './types';

/**
 * Modalità demo: dati finti salvati nel browser.
 * Si attiva con VITE_DEMO=1 e serve solo per provare l'interfaccia
 * senza un progetto Supabase collegato.
 */
export const isDemo = import.meta.env.VITE_DEMO === '1';

const STORAGE_KEY = 'pennapp.demo.v2';
const AUTH_KEY = 'pennapp.demo.auth';

interface DemoState {
  settings: Settings;
  bookings: Booking[];
}

function uid() {
  return crypto.randomUUID();
}

function code() {
  return Math.random().toString(36).slice(2, 8).toUpperCase();
}

function isoAt(date: string, time: string) {
  return `${date}T${time}:00`;
}

function seedBookings(): Booking[] {
  const today = todayISO();

  const rows: Array<{
    date: string;
    time: string;
    name: string;
    phone: string;
    email?: string;
    guests: number;
    status: BookingStatus;
    notes?: string;
    source?: Booking['source'];
  }> = [
    {
      date: addDays(today, -1),
      time: '20:00',
      name: 'Giulia Ferri',
      phone: '333 118 4420',
      guests: 2,
      status: 'completed',
      source: 'phone',
    },
    {
      date: today,
      time: '12:30',
      name: 'Luca Moretti',
      phone: '340 552 1180',
      email: 'luca.moretti@esempio.it',
      guests: 4,
      status: 'confirmed',
      source: 'public',
      notes: 'Un seggiolone, grazie.',
    },
    {
      date: today,
      time: '13:00',
      name: 'Sara Colombo',
      phone: '347 201 9931',
      guests: 2,
      status: 'pending',
      source: 'public',
    },
    {
      date: today,
      time: '19:30',
      name: 'Famiglia Rinaldi',
      phone: '335 889 7742',
      email: 'rinaldi@esempio.it',
      guests: 6,
      status: 'confirmed',
      source: 'phone',
      notes: 'Compleanno, portare la candelina.',
    },
    {
      date: today,
      time: '20:00',
      name: 'Andrea Bassi',
      phone: '331 447 1290',
      guests: 3,
      status: 'seated',
      source: 'staff',
    },
    {
      date: today,
      time: '20:30',
      name: 'Elena Riva',
      phone: '346 990 3122',
      email: 'elena.riva@esempio.it',
      guests: 4,
      status: 'confirmed',
      source: 'public',
      notes: 'Tavolo tranquillo se possibile.',
    },
    {
      date: addDays(today, 1),
      time: '20:00',
      name: 'Marco Villa',
      phone: '339 442 8871',
      guests: 2,
      status: 'pending',
      source: 'public',
    },
    {
      date: addDays(today, 1),
      time: '21:00',
      name: 'Chiara De Luca',
      phone: '328 771 0934',
      guests: 4,
      status: 'confirmed',
      source: 'phone',
    },
    {
      date: addDays(today, 2),
      time: '19:30',
      name: 'Tavolo Sarti',
      phone: '02 8942 1177',
      email: 'sarti@esempio.it',
      guests: 8,
      status: 'confirmed',
      source: 'phone',
      notes: 'Due tavoli da quattro.',
    },
    {
      date: addDays(today, 4),
      time: '12:45',
      name: 'Paola Greco',
      phone: '333 019 2288',
      guests: 2,
      status: 'confirmed',
      source: 'public',
    },
    {
      date: addDays(today, 6),
      time: '20:15',
      name: 'Davide Fontana',
      phone: '347 665 0912',
      guests: 5,
      status: 'confirmed',
      source: 'public',
      notes: 'Una persona vegetariana.',
    },
  ];

  return rows.map((row, index) => ({
    id: uid(),
    code: `DM${String(1000 + index)}`,
    customer_name: row.name,
    customer_phone: row.phone,
    customer_email: row.email ?? null,
    booking_date: row.date,
    booking_time: row.time,
    guests: row.guests,
    status: row.status,
    notes: row.notes ?? null,
    source: row.source ?? 'public',
    created_by: null,
    created_at: isoAt(addDays(today, -index % 5), '10:00'),
    updated_at: isoAt(today, '10:00'),
  }));
}

function seed(): DemoState {
  return {
    settings: {
      id: 1,
      restaurant_name: 'Pennapp',
      tagline: 'Pasta fresca, vini naturali, tavole lunghe. Dal 2014, ogni giorno.',
      phone: '+39 02 8942 1177',
      address: 'Via Tortona 12, Milano',
      notification_email: 'drivenikgiarru@gmail.com',
      max_covers_per_service: 40,
      slot_minutes: 30,
      lunch_start: '12:00',
      lunch_end: '14:30',
      dinner_start: '19:00',
      dinner_end: '22:30',
      closed_days: [1],
      updated_at: new Date().toISOString(),
    },
    bookings: seedBookings(),
  };
}

function read(): DemoState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as DemoState;
      if (parsed.settings && Array.isArray(parsed.bookings)) return parsed;
    }
  } catch {
    // seed pulito
  }
  const fresh = seed();
  write(fresh);
  return fresh;
}

function write(state: DemoState) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // ignora quota
  }
}

function touch(booking: Booking): Booking {
  return { ...booking, updated_at: new Date().toISOString() };
}

export function demoIsSignedIn() {
  return localStorage.getItem(AUTH_KEY) === '1';
}

export function demoSetSignedIn(value: boolean) {
  localStorage.setItem(AUTH_KEY, value ? '1' : '0');
}

export const demo = {
  settings(): Settings {
    return read().settings;
  },

  saveSettings(patch: Partial<Settings>): Settings {
    const state = read();
    state.settings = { ...state.settings, ...patch, updated_at: new Date().toISOString() };
    write(state);
    return state.settings;
  },

  bookings(): Booking[] {
    return read().bookings;
  },

  createBooking(input: BookingInput): Booking {
    const state = read();
    const booking: Booking = {
      id: uid(),
      code: code(),
      customer_name: input.customer_name,
      customer_phone: input.customer_phone,
      customer_email: input.customer_email ?? null,
      booking_date: input.booking_date,
      booking_time: input.booking_time,
      guests: input.guests,
      status: input.status,
      notes: input.notes ?? null,
      source: input.source,
      created_by: input.created_by ?? null,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    state.bookings = [...state.bookings, booking];
    write(state);
    return booking;
  },

  updateBooking(id: string, patch: Partial<BookingInput>): void {
    const state = read();
    state.bookings = state.bookings.map((booking) =>
      booking.id === id ? touch({ ...booking, ...patch } as Booking) : booking,
    );
    write(state);
  },

  setStatus(id: string, status: BookingStatus): void {
    const state = read();
    state.bookings = state.bookings.map((booking) =>
      booking.id === id ? touch({ ...booking, status }) : booking,
    );
    write(state);
  },

  deleteBooking(id: string): void {
    const state = read();
    state.bookings = state.bookings.filter((booking) => booking.id !== id);
    write(state);
  },

  publicConfig(): PublicConfig {
    const { id: _id, updated_at: _updated, ...rest } = read().settings;
    return rest;
  },

  availability(date: string): Availability {
    const { settings, bookings } = read();
    const day = new Date(`${date}T12:00:00`).getDay();
    if (date < todayISO() || settings.closed_days.includes(day)) {
      return { closed: true, services: [] };
    }

    const services = (
      [
        ['lunch', settings.lunch_start, settings.lunch_end],
        ['dinner', settings.dinner_start, settings.dinner_end],
      ] as const
    ).map(([name, start, end]) => {
      const used = bookings
        .filter(
          (booking) =>
            booking.booking_date === date &&
            booking.status !== 'cancelled' &&
            booking.status !== 'no_show' &&
            booking.booking_time >= start &&
            booking.booking_time <= end,
        )
        .reduce((total, booking) => total + booking.guests, 0);

      const slots: Array<{ time: string; seats_left: number }> = [];
      let cursor = minutesOf(start);
      const last = minutesOf(end);
      while (cursor <= last) {
        slots.push({
          time: `${String(Math.floor(cursor / 60)).padStart(2, '0')}:${String(cursor % 60).padStart(2, '0')}`,
          seats_left: Math.max(settings.max_covers_per_service - used, 0),
        });
        cursor += settings.slot_minutes;
      }

      return {
        name,
        start,
        end,
        seats_left: Math.max(settings.max_covers_per_service - used, 0),
        slots,
      };
    });

    return { closed: false, services };
  },

  createPublicBooking(input: {
    name: string;
    phone: string;
    email: string;
    date: string;
    time: string;
    guests: number;
    notes: string;
  }): PublicBookingResult {
    const { settings, bookings } = read();
    if (settings.closed_days.includes(new Date(`${input.date}T12:00:00`).getDay())) {
      throw new Error('Il ristorante è chiuso in questa data.');
    }

    const inLunch = input.time >= settings.lunch_start && input.time <= settings.lunch_end;
    const start = inLunch ? settings.lunch_start : settings.dinner_start;
    const end = inLunch ? settings.lunch_end : settings.dinner_end;
    const used = bookings
      .filter(
        (booking) =>
          booking.booking_date === input.date &&
          booking.status !== 'cancelled' &&
          booking.status !== 'no_show' &&
          booking.booking_time >= start &&
          booking.booking_time <= end,
      )
      .reduce((total, booking) => total + booking.guests, 0);

    if (used + input.guests > settings.max_covers_per_service) {
      throw new Error('Posti esauriti in questo servizio. Prova un altro orario o chiamaci.');
    }

    const booking = demo.createBooking({
      customer_name: input.name,
      customer_phone: input.phone,
      customer_email: input.email || null,
      booking_date: input.date,
      booking_time: input.time,
      guests: input.guests,
      status: 'pending',
      notes: input.notes || null,
      source: 'public',
      created_by: null,
    });

    return {
      code: booking.code,
      name: booking.customer_name,
      date: booking.booking_date,
      time: booking.booking_time,
      guests: booking.guests,
    };
  },

  reset() {
    write(seed());
  },

  resetAuth() {
    localStorage.removeItem(AUTH_KEY);
  },
};
