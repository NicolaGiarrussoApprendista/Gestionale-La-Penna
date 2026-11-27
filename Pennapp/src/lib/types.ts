export type BookingStatus =
  | 'pending'
  | 'confirmed'
  | 'seated'
  | 'completed'
  | 'cancelled'
  | 'no_show';

export interface Booking {
  id: string;
  code: string;
  customer_name: string;
  customer_phone: string;
  customer_email: string | null;
  booking_date: string;
  booking_time: string;
  guests: number;
  status: BookingStatus;
  notes: string | null;
  source: 'public' | 'staff' | 'phone';
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface BookingInput {
  customer_name: string;
  customer_phone: string;
  customer_email: string | null;
  booking_date: string;
  booking_time: string;
  guests: number;
  status: BookingStatus;
  notes: string | null;
  source: 'public' | 'staff' | 'phone';
  created_by?: string | null;
}

export interface Settings {
  id: number;
  restaurant_name: string;
  tagline: string;
  phone: string;
  address: string;
  notification_email: string;
  max_covers_per_service: number;
  slot_minutes: number;
  lunch_start: string;
  lunch_end: string;
  dinner_start: string;
  dinner_end: string;
  closed_days: number[];
  updated_at: string;
}

export type PublicConfig = Omit<Settings, 'id' | 'updated_at'>;

export interface AvailabilitySlot {
  time: string;
  seats_left: number;
}

export interface AvailabilityService {
  name: 'lunch' | 'dinner';
  start: string;
  end: string;
  seats_left: number;
  slots: AvailabilitySlot[];
}

export interface Availability {
  closed: boolean;
  services: AvailabilityService[];
}

export interface Profile {
  id: string;
  username: string;
  display_name: string;
  role: 'owner' | 'staff';
  created_at: string;
}

export interface PublicBookingResult {
  code: string;
  name: string;
  date: string;
  time: string;
  guests: number;
}

export const STATUS_META: Record<
  BookingStatus,
  { label: string; tone: 'wait' | 'ok' | 'live' | 'done' | 'off' }
> = {
  pending: { label: 'In attesa', tone: 'wait' },
  confirmed: { label: 'Confermata', tone: 'ok' },
  seated: { label: 'A tavola', tone: 'live' },
  completed: { label: 'Conclusa', tone: 'done' },
  cancelled: { label: 'Annullata', tone: 'off' },
  no_show: { label: 'No-show', tone: 'off' },
};
