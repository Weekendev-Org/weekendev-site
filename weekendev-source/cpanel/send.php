<?php
/*
 * Weekendev contact form handler for cPanel hosting (uses PHP mail()).
 * Lives at public_html/contact/send.php. The form on /contact/ posts here.
 *
 * TO_EMAIL:   where messages are delivered. Create this mailbox (or a forwarder) in cPanel -> Email Accounts.
 * FROM_EMAIL: must be an address on this domain, or mail providers may mark messages as spam.
 * Every message is also saved to weekendev-contact-messages.log in your home folder
 * (one level above public_html, so it is never public), in case an email goes astray.
 */
const TO_EMAIL   = 'hello@weekendev.com';
const FROM_EMAIL = 'no-reply@weekendev.com';

function back_to($path) { header('Location: ' . $path, true, 303); exit; }

function fail_page($msg) {
  http_response_code(400);
  $m = htmlspecialchars($msg, ENT_QUOTES, 'UTF-8');
  echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
     . '<meta name="robots" content="noindex"><title>Message not sent | Weekendev</title><link rel="stylesheet" href="/assets/css/style.css"></head>'
     . '<body><main class="section"><div class="container" style="max-width:640px;padding-block:8rem">'
     . '<h1 style="font-size:2.4rem;margin-bottom:1rem">Your message wasn&rsquo;t sent.</h1><p style="margin-bottom:2rem">' . $m . '</p>'
     . '<a class="btn" href="javascript:history.back()">Go back to the form</a></div></main></body></html>';
  exit;
}

function cut($s, $max) { return function_exists('mb_substr') ? mb_substr($s, 0, $max, 'UTF-8') : substr($s, 0, $max); }
function one_line($s) { return trim(str_replace(["\r", "\n", "\0"], ' ', $s)); }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') back_to('/contact/');

// Read the raw body so repeated fields (topic=seo&topic=website) are all kept.
$fields = [];
foreach (explode('&', (string) file_get_contents('php://input')) as $pair) {
  if ($pair === '') continue;
  $kv = explode('=', $pair, 2);
  $fields[urldecode($kv[0])][] = urldecode($kv[1] ?? '');
}
$get = function ($k, $max = 200) use ($fields) { return cut(trim($fields[$k][0] ?? ''), $max); };

// Spam trap: real visitors never see or fill this field.
if ($get('company_url') !== '') back_to('/thank-you/');

$name     = one_line($get('name', 120));
$email    = one_line($get('email', 200));
$business = one_line($get('business', 160));
$website  = one_line($get('website', 300));
$budget   = one_line($get('budget', 60));
$message  = $get('message', 8000);
$topics   = array_slice(array_map(function ($t) { return one_line(cut($t, 40)); }, $fields['topic'] ?? []), 0, 10);

if ($name === '' || $message === '') fail_page('Please add your name and a short message, then try again.');
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) fail_page('That email address doesn't look right. Please check it and try again.');

$body = "New enquiry from the Weekendev website\n\n"
      . "Name:     $name\n"
      . "Email:    $email\n"
      . "Business: " . ($business ?: '-') . "\n"
      . "Website:  " . ($website ?: '-') . "\n"
      . "Help with: " . ($topics ? implode(', ', $topics) : '-') . "\n"
      . "Budget:   " . ($budget ?: '-') . "\n\n"
      . "Message:\n$message\n\n"
      . "--\nSent " . gmdate('Y-m-d H:i') . " UTC from " . ($_SERVER['REMOTE_ADDR'] ?? 'unknown IP') . "\n";

$subject = '=?UTF-8?B?' . base64_encode("New enquiry: $name" . ($business ? " ($business)" : '')) . '?=';
$headers = implode("\r\n", [
  'From: Weekendev website <' . FROM_EMAIL . '>',
  'Reply-To: ' . $email,
  'MIME-Version: 1.0',
  'Content-Type: text/plain; charset=UTF-8',
  'Content-Transfer-Encoding: 8bit',
]);

// Backup copy outside public_html.
$log = dirname(__DIR__, 2) . '/weekendev-contact-messages.log';
$saved = @file_put_contents($log, json_encode([
  'at' => gmdate('c'), 'name' => $name, 'email' => $email, 'business' => $business, 'website' => $website,
  'topics' => $topics, 'budget' => $budget, 'message' => $message,
], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . PHP_EOL, FILE_APPEND | LOCK_EX) !== false;

$sent = @mail(TO_EMAIL, $subject, $body, $headers, '-f' . FROM_EMAIL);
if (!$sent) $sent = @mail(TO_EMAIL, $subject, $body, $headers);

if ($sent || $saved) back_to('/thank-you/');
fail_page('Something went wrong on our side. Please try again in a few minutes.');
