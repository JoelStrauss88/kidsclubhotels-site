// Booking.com affiliate ID — set this once to activate commissions site-wide
const BOOKING_AID = ''; // e.g. '1234567'
if (BOOKING_AID) {
  document.querySelectorAll('a[href*="booking.com/search"], a[href*="booking.com/hotel"]').forEach(function(a) {
    try {
      var url = new URL(a.href);
      url.searchParams.set('aid', BOOKING_AID);
      a.href = url.toString();
    } catch(e) {}
  });
}
