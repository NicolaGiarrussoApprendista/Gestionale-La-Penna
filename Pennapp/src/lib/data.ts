import { supabase } from './supabase';
import { demo, isDemo } from './demo';
import type {
  Availability,
  Booking,
  BookingInput,
  BookingStatus,
  PublicBookingResult,
  PublicConfig,
  Settings,
} from './types';

function normalizeSettings<T extends Settings | PublicConfig>(row: T): T {
  return {
    ...row,
    lunch_start: row.lunch_start.slice(0, 5),
    lunch_end: row.lunch_end.slice(0, 5),
    dinner_start: row.dinner_start.slice(0, 5),
    dinner_end: row.dinner_end.slice(0, 5),
  };
}

function asc(a: Booking, b: Booking) {
  return (
    a.booking_date.localeCompare(b.booking_date) ||
    a.booking_time.localeCompare(b.booking_time)
  );
}

export async function staffExists(): Promise<boolean> {
  if (isDemo) return true;

  const { data, error } = await supabase.rpc('staff_exists');
  if (error) throw new Error(error.message);
  return Boolean(data);
}

export async function fetchPublicConfig(): Promise<PublicConfig> {
  if (isDemo) return normalizeSettings(demo.publicConfig());

  const { data, error } = await supabase.rpc('get_public_config');
  if (error) throw new Error(error.message);
  return normalizeSettings(data as PublicConfig);
}

export async function fetchAvailability(date: string): Promise<Availability> {
  if (isDemo) return demo.availability(date);

  const { data, error } = await supabase.rpc('get_availability', { p_date: date });
  if (error) throw new Error(error.message);
  return data as Availability;
}

export async function createPublicBooking(input: {
  name: string;
  phone: string;
  email: string;
  date: string;
  time: string;
  guests: number;
  notes: string;
  website?: string;
}): Promise<PublicBookingResult> {
  if (isDemo) {
    if (input.website) throw new Error('Richiesta non valida.');
    return demo.createPublicBooking(input);
  }

  const { data, error } = await supabase.rpc('create_public_booking', {
    p_name: input.name,
    p_phone: input.phone,
    p_email: input.email,
    p_date: input.date,
    p_time: input.time,
    p_guests: input.guests,
    p_notes: input.notes,
    p_website: input.website ?? '',
  });
  if (error) throw new Error(error.message);
  return data as PublicBookingResult;
}

export async function fetchSettings(): Promise<Settings> {
  if (isDemo) return normalizeSettings(demo.settings());

  const { data, error } = await supabase
    .from('restaurant_settings')
    .select('*')
    .eq('id', 1)
    .single();
  if (error) throw new Error(error.message);
  return normalizeSettings(data as Settings);
}

export async function updateSettings(patch: Partial<Settings>): Promise<void> {
  if (isDemo) {
    demo.saveSettings(patch);
    return;
  }

  const { error } = await supabase.from('restaurant_settings').update(patch).eq('id', 1);
  if (error) throw new Error(error.message);
}

export async function fetchBookings(params: {
  from: string;
  to: string;
  status?: BookingStatus | 'all';
  search?: string;
}): Promise<Booking[]> {
  if (isDemo) {
    const search = params.search?.trim().toLowerCase() ?? '';
    return demo
      .bookings()
      .filter((booking) => booking.booking_date >= params.from && booking.booking_date <= params.to)
      .filter((booking) => !params.status || params.status === 'all' || booking.status === params.status)
      .filter(
        (booking) =>
          !search ||
          booking.customer_name.toLowerCase().includes(search) ||
          booking.customer_phone.toLowerCase().includes(search) ||
          booking.code.toLowerCase().includes(search),
      )
      .sort(asc)
      .slice(0, 800);
  }

  let query = supabase
    .from('bookings')
    .select('*')
    .gte('booking_date', params.from)
    .lte('booking_date', params.to)
    .order('booking_date', { ascending: true })
    .order('booking_time', { ascending: true })
    .limit(800);

  if (params.status && params.status !== 'all') {
    query = query.eq('status', params.status);
  }

  const search = params.search?.replace(/[%,()]/g, ' ').trim();
  if (search) {
    query = query.or(
      `customer_name.ilike.%${search}%,customer_phone.ilike.%${search}%,code.ilike.%${search}%`,
    );
  }

  const { data, error } = await query;
  if (error) throw new Error(error.message);
  return (data ?? []).map((row) => ({ ...row, booking_time: row.booking_time.slice(0, 5) }));
}

export async function createBooking(input: BookingInput): Promise<Booking> {
  if (isDemo) return demo.createBooking(input);

  const { data, error } = await supabase
    .from('bookings')
    .insert({
      ...input,
      code: '',
    })
    .select('*')
    .single();
  if (error) throw new Error(error.message);
  return { ...data, booking_time: data.booking_time.slice(0, 5) } as Booking;
}

export async function updateBooking(id: string, patch: Partial<BookingInput>): Promise<void> {
  if (isDemo) {
    demo.updateBooking(id, patch);
    return;
  }

  const { error } = await supabase.from('bookings').update(patch).eq('id', id);
  if (error) throw new Error(error.message);
}

export async function setBookingStatus(id: string, status: BookingStatus): Promise<void> {
  if (isDemo) {
    demo.setStatus(id, status);
    return;
  }

  const { error } = await supabase.from('bookings').update({ status }).eq('id', id);
  if (error) throw new Error(error.message);
}

export async function deleteBooking(id: string): Promise<void> {
  if (isDemo) {
    demo.deleteBooking(id);
    return;
  }

  const { error } = await supabase.from('bookings').delete().eq('id', id);
  if (error) throw new Error(error.message);
}
