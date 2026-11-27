import { useEffect, useState } from 'react';
import { Trash2 } from 'lucide-react';
import { useAuth } from '../../lib/auth';
import { createBooking, deleteBooking, updateBooking } from '../../lib/data';
import { sendBookingEmail } from '../../lib/notify';
import { addDays, formatFullDate, todayISO } from '../../lib/dates';
import type { Booking, BookingStatus } from '../../lib/types';
import { STATUS_META } from '../../lib/types';
import { Button, Field, Modal, useToast } from '../../components/ui';
import { useRestaurant } from '../../lib/restaurant';

interface Props {
  open: boolean;
  booking: Booking | null;
  defaultDate: string;
  onClose: () => void;
  onSaved: () => void;
}

const STATUS_OPTIONS: BookingStatus[] = [
  'pending',
  'confirmed',
  'seated',
  'completed',
  'cancelled',
  'no_show',
];

export default function BookingEditor({ open, booking, defaultDate, onClose, onSaved }: Props) {
  const { profile } = useAuth();
  const { settings } = useRestaurant();
  const { push } = useToast();

  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [date, setDate] = useState(defaultDate);
  const [time, setTime] = useState('20:00');
  const [guests, setGuests] = useState(2);
  const [status, setStatus] = useState<BookingStatus>('confirmed');
  const [notes, setNotes] = useState('');

  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    if (!open) return;
    setError(null);
    setConfirmDelete(false);
    if (booking) {
      setName(booking.customer_name);
      setPhone(booking.customer_phone);
      setEmail(booking.customer_email ?? '');
      setDate(booking.booking_date);
      setTime(booking.booking_time.slice(0, 5));
      setGuests(booking.guests);
      setStatus(booking.status);
      setNotes(booking.notes ?? '');
    } else {
      setName('');
      setPhone('');
      setEmail('');
      setDate(defaultDate || todayISO());
      setTime(
        settings && settings.dinner_start <= '20:00' && settings.dinner_end >= '20:00'
          ? '20:00'
          : (settings?.dinner_start ?? '20:00'),
      );
      setGuests(2);
      setStatus('confirmed');
      setNotes('');
    }
  }, [open, booking, defaultDate, settings]);

  async function handleSave() {
    setError(null);

    if (name.trim().length < 2) {
      setError('Inserisci il nome del cliente.');
      return;
    }
    if (phone.replace(/\D/g, '').length < 6) {
      setError('Inserisci un numero di telefono valido.');
      return;
    }
    if (!date) {
      setError('Scegli una data.');
      return;
    }

    setBusy(true);
    try {
      if (booking) {
        await updateBooking(booking.id, {
          customer_name: name.trim(),
          customer_phone: phone.trim(),
          customer_email: email.trim() || null,
          booking_date: date,
          booking_time: time,
          guests,
          status,
          notes: notes.trim() || null,
        });
        push('Prenotazione aggiornata.');
      } else {
        const created = await createBooking({
          customer_name: name.trim(),
          customer_phone: phone.trim(),
          customer_email: email.trim() || null,
          booking_date: date,
          booking_time: time,
          guests,
          status,
          notes: notes.trim() || null,
          source: 'staff',
          created_by: profile?.id ?? null,
        });

        if (settings?.notification_email) {
          const sent = await sendBookingEmail(settings.notification_email, {
            ...created,
            booking_time: created.booking_time.slice(0, 5),
          });
          if (!sent.ok) {
            push(
              sent.error
                ? `Prenotazione salvata, ma la notifica email non è partita: ${sent.error}`
                : 'Prenotazione salvata, ma la notifica email non è partita.',
              'error',
            );
          }
        }
        push('Prenotazione creata.');
      }
      onSaved();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Salvataggio non riuscito.');
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete() {
    if (!booking) return;
    setBusy(true);
    try {
      await deleteBooking(booking.id);
      push('Prenotazione eliminata.');
      onSaved();
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Eliminazione non riuscita.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <Modal
      open={open}
      title={booking ? 'Modifica prenotazione' : 'Nuova prenotazione'}
      subtitle={
        booking
          ? `${booking.code} · ${formatFullDate(booking.booking_date)}`
          : 'Inserisci i dati del tavolo.'
      }
      onClose={onClose}
      footer={
        <div className="modal__actions">
          {booking ? (
            <div className="modal__delete">
              {confirmDelete ? (
                <>
                  <span>Eliminare?</span>
                  <Button variant="danger" onClick={handleDelete} loading={busy}>
                    Sì, elimina
                  </Button>
                  <Button variant="quiet" onClick={() => setConfirmDelete(false)}>
                    No
                  </Button>
                </>
              ) : (
                <Button variant="quiet" onClick={() => setConfirmDelete(true)}>
                  <Trash2 size={15} strokeWidth={1.8} /> Elimina
                </Button>
              )}
            </div>
          ) : (
            <span />
          )}
          <div className="modal__actions-right">
            <Button variant="ghost" onClick={onClose}>
              Annulla
            </Button>
            <Button onClick={handleSave} loading={busy}>
              {booking ? 'Salva modifiche' : 'Crea prenotazione'}
            </Button>
          </div>
        </div>
      }
    >
      <div className="form-grid">
        <Field label="Nome e cognome">
          {(props) => (
            <input
              {...props}
              className="input"
              value={name}
              onChange={(event) => setName(event.target.value)}
              autoFocus
              placeholder="Mario Rossi"
            />
          )}
        </Field>
        <Field label="Telefono">
          {(props) => (
            <input
              {...props}
              className="input"
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
              inputMode="tel"
              placeholder="333 123 4567"
            />
          )}
        </Field>
      </div>

      <Field label="Email">
        {(props) => (
          <input
            {...props}
            className="input"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="cliente@esempio.it"
          />
        )}
      </Field>

      <div className="form-grid form-grid--three">
        <Field label="Data">
          {(props) => (
            <input
              {...props}
              className="input"
              type="date"
              min={addDays(todayISO(), -365)}
              value={date}
              onChange={(event) => setDate(event.target.value)}
            />
          )}
        </Field>
        <Field label="Ora">
          {(props) => (
            <input
              {...props}
              className="input"
              type="time"
              value={time}
              onChange={(event) => setTime(event.target.value)}
            />
          )}
        </Field>
        <Field label="Ospiti">
          {(props) => (
            <input
              {...props}
              className="input"
              type="number"
              min={1}
              max={40}
              value={guests}
              onChange={(event) => setGuests(Number(event.target.value))}
            />
          )}
        </Field>
      </div>

      <Field label="Stato">
        {(props) => (
          <select
            {...props}
            className="input input--select"
            value={status}
            onChange={(event) => setStatus(event.target.value as BookingStatus)}
          >
            {STATUS_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {STATUS_META[option].label}
              </option>
            ))}
          </select>
        )}
      </Field>

      <Field label="Note">
        {(props) => (
          <textarea
            {...props}
            className="input input--textarea"
            rows={3}
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            placeholder="Allergie, seggiolone, richieste particolari…"
          />
        )}
      </Field>

      {error ? (
        <p className="form-error" role="alert">
          {error}
        </p>
      ) : null}
    </Modal>
  );
}
