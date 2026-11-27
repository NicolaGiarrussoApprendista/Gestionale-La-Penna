import { formatFullDate } from './dates';
import { isDemo } from './demo';

export interface NotifiableBooking {
  code: string;
  customer_name: string;
  customer_phone: string;
  customer_email?: string | null;
  booking_date: string;
  booking_time: string;
  guests: number;
  notes?: string | null;
  status?: string;
  source?: string;
}

/**
 * Invia i dati della prenotazione via email usando FormSubmit
 * (https://formsubmit.co). Non servono chiavi API: il primo invio
 * manda una email di attivazione all'indirizzo configurato.
 */
export async function sendBookingEmail(
  address: string,
  booking: NotifiableBooking,
): Promise<{ ok: boolean; error?: string }> {
  const target = address.trim();
  if (!target) return { ok: false, error: 'Indirizzo di notifica non configurato.' };

  // In demo nessuna email parte davvero: simuliamo l'esito.
  if (isDemo) {
    await new Promise((resolve) => window.setTimeout(resolve, 450));
    return { ok: true };
  }

  const when = `${formatFullDate(booking.booking_date)} alle ${booking.booking_time.slice(0, 5)}`;

  try {
    const response = await fetch(`https://formsubmit.co/ajax/${encodeURIComponent(target)}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify({
        _subject: `Prenotazione ${booking.code} · ${booking.customer_name} · ${when}`,
        _template: 'table',
        _captcha: 'false',
        _replyto: booking.customer_email ?? '',
        Codice: booking.code,
        Cliente: booking.customer_name,
        Telefono: booking.customer_phone,
        'Email cliente': booking.customer_email || '—',
        Quando: when,
        Ospiti: String(booking.guests),
        Stato: booking.status ?? 'pending',
        Origine: booking.source ?? 'public',
        Note: booking.notes || '—',
      }),
    });

    if (!response.ok) {
      return { ok: false, error: `Invio email non riuscito (${response.status}).` };
    }

    // FormSubmit risponde 200 anche quando l'invio non è andato a buon fine:
    // l'esito vero è nel campo "success" del corpo JSON.
    const payload = (await response.json().catch(() => null)) as
      | { success?: string | boolean; message?: string }
      | null;

    if (payload && String(payload.success) === 'false') {
      const raw = payload.message?.trim() ?? '';
      if (/activation/i.test(raw)) {
        return {
          ok: false,
          error: `Serve un'attivazione: apri l'email inviata a ${target} e clicca "Activate Form".`,
        };
      }
      return {
        ok: false,
        error: raw || 'Invio email non riuscito.',
      };
    }

    return { ok: true };
  } catch (error) {
    return {
      ok: false,
      error: error instanceof Error ? error.message : 'Invio email non riuscito.',
    };
  }
}
