// The example projects people find on their first start. Designed by hand from the component library: none of it is model output.
// build.py draws them. A screen is [id, flow, name, what it is for, components]; '@id' opens another screen.
const fs = require('fs'), vm = require('vm'), path = require('path'), proto = path.join(__dirname, '..', 'prototype')
const load = (f, get, more = {}) => { const c = vm.createContext({ ICONS: {}, ...more }); vm.runInContext(fs.readFileSync(path.join(proto, f), 'utf8') + `;globalThis.out=${get}`, c); return c.out }
const look = load('kit/styles.js', 'lookBrand')
const pic = (id, q) => ({ q, src: `library/photos/${id}.jpg` })
const bar = (L, on) => ({ c: 'tab-bar', items: L.map(([id, icon, title]) => id === on ? { icon, title, on: true } : { icon, title, to: '@' + id }) })
const APPS = []

// ------------------------------------------------------------------ Sprout
{
  const T = [['home', 'home', 'Today'], ['plants', 'leaf', 'Plants'], ['calendar', 'calendar', 'Calendar']], P = {
    nessie: pic('plant-1', 'fern in a white pot'), sven: pic('houseplant-2', 'snake plant'), figs: pic('houseplant-1', 'small fig trees'), ivy: pic('houseplant-3', 'climbing plant'), spikes: pic('cactus-1', 'cactus pots'), frida: pic('fern-1', 'fern leaves') }
  APPS.push({ id: 'example-sprout', name: 'Sprout', about: 'Keep houseplants alive: see what needs water today, add a plant from a photo and follow its care.', for: 'people who love plants and forget to water them',
    brand: look('soft', { primary: '#2f7a45', back: 'tint' }), tabs: ['home', 'plants', 'calendar'],
    facts: ['Ada has six plants', 'Nessie: bird’s nest fern, bathroom, 200 ml every 5 days', 'Sven: snake plant, bedroom, every 14 days', 'The figs: living room, 300 ml every 7 days', 'Today is Saturday 9 January'],
    flows: [{ id: 'care', name: 'Daily care', goal: 'Someone sees which plant is thirsty, waters it and ticks it off' }, { id: 'add', name: 'Add a plant', goal: 'Someone adds a new plant from a photo' }, { id: 'start', name: 'First run', goal: 'Someone new understands the app and sets a reminder' }],
    screens: [
      ['home', 'care', 'Today', 'See which plants need care today', [
        { c: 'nav-bar', v: 'profile', user: 'Ada Lind', title: 'Good morning, Ada', text: '2 plants are thirsty', items: [{ icon: 'bell', on: true, to: '@reminders' }] },
        { c: 'card', v: 'cover', img: P.nessie, title: 'Water Nessie', text: 'Bird’s nest fern, 200 ml', badge: 'Due today', to: '@plant' },
        { c: 'checklist', v: 'card', title: 'Also today', items: [{ title: 'Water the figs', text: '300 ml, living room' }, { title: 'Mist Frida', text: 'Kitchen', on: true }] },
        { c: 'carousel', v: 'small', title: 'Next up', action: { title: 'See all', to: '@plants' }, items: [{ img: P.ivy, title: 'Ivy', text: 'Tomorrow', to: '@plant' }, { img: P.spikes, title: 'Spikes', text: 'In 6 days', to: '@plant' }, { img: P.sven, title: 'Sven', text: 'In 9 days', to: '@plant' }] },
        bar(T, 'home')]],
      ['plants', 'care', 'Plants', 'All plants with their next watering', [
        { c: 'nav-bar', v: 'large', title: 'Your plants', items: [{ icon: 'plus', to: '@photo' }] },
        { c: 'chips', items: [{ title: 'All 6', on: true }, { title: 'Bedroom' }, { title: 'Kitchen' }, { title: 'Bathroom' }] },
        { c: 'grid', v: 'cards', items: [{ img: P.nessie, title: 'Nessie', text: 'Bird’s nest fern', badge: 'Today', to: '@plant' }, { img: P.figs, title: 'The figs', text: 'Ficus', badge: 'Today', to: '@plant' }, { img: P.ivy, title: 'Ivy', text: 'Climbing plant', to: '@plant' }, { img: P.sven, title: 'Sven', text: 'Snake plant', to: '@plant' }, { img: P.spikes, title: 'Spikes', text: 'Four cacti', to: '@plant' }, { img: P.frida, title: 'Frida', text: 'Wood fern', to: '@plant' }] },
        bar(T, 'plants')]],
      ['plant', 'care', 'Nessie', 'One plant: how to care for it and when it was watered', [
        { c: 'nav-bar', v: 'overlay', back: true, items: [{ icon: 'pencil' }] },
        { c: 'hero', v: 'cover', img: P.nessie, title: 'Nessie', text: 'Bird’s nest fern, bathroom' },
        { c: 'info-tiles', items: [{ icon: 'droplet', title: 'Every 5 days', value: '200 ml' }, { icon: 'sun', title: 'Light', value: 'Shade' }] },
        { c: 'alert', v: 'info', icon: 'droplet', title: 'Water around the edge', text: 'Not into the middle, or the new leaves rot.' },
        { c: 'timeline', title: 'Care so far', items: [{ icon: 'droplet', title: 'Watered', value: '4 Jan', on: true }, { icon: 'droplet', title: 'Watered', value: '30 Dec' }, { icon: 'flower', title: 'New pot', value: '12 Dec' }] },
        { c: 'button-bar', button: { title: 'I watered Nessie', to: '@watered' } }]],
      ['watered', 'care', 'Watered', 'Confirm the watering and say when the next one is', [
        { c: 'success', title: 'Nessie says thanks', text: 'Next water on Thursday 14 January. We will remind you in the morning.' },
        { c: 'streak', v: 'card', value: 12, title: 'without a dry plant', items: ['M', 'T', 'W', 'T', 'F', 'S', 'S'].map((title, i) => ({ title, on: i < 6 })) },
        { c: 'button-bar', button: { title: 'Back to today', to: '@home' } }]],
      ['calendar', 'care', 'Calendar', 'Plan the watering for the month', [
        { c: 'nav-bar', v: 'large', title: 'Calendar' },
        { c: 'calendar', v: 'card', title: 'January 2027', value: 9, items: [4, 9, 10, 14, 15, 16, 18, 21, 26].map(value => ({ value })) },
        { c: 'list', v: 'card', title: 'Coming up', items: [{ icon: 'droplet', title: 'Ivy', text: '150 ml, kitchen', value: 'Sun 10', to: '@plant' }, { icon: 'droplet', title: 'Nessie', text: '200 ml, bathroom', value: 'Thu 14', to: '@plant' }, { icon: 'droplet', title: 'Spikes', text: 'A small sip, study', value: 'Fri 15', to: '@plant' }] },
        bar(T, 'calendar')]],
      ['photo', 'add', 'Is this your plant?', 'Confirm which plant the photo shows', [
        { c: 'nav-bar', v: 'plain', title: 'Is this your plant?', back: true },
        { c: 'image', v: 'wide', img: P.sven },
        { c: 'choice-list', v: 'cards', title: 'It looks most like', items: [{ icon: 'leaf', title: 'Snake plant', text: 'Upright leaves with a pale edge', on: true }, { icon: 'leaf', title: 'Aloe vera', text: 'Thick leaves with small teeth' }, { icon: 'search', title: 'Something else', text: 'Search by name' }] },
        { c: 'button-bar', button: { title: 'Yes, that is it', to: '@place' }, button2: { title: 'Take another photo' }, v: 'stacked' }]],
      ['place', 'add', 'Where does it live?', 'Give the plant a name and a place', [
        { c: 'nav-bar', v: 'plain', title: 'Give it a home', back: true },
        { c: 'field', title: 'Name', value: 'Sven', icon: 'pencil' },
        { c: 'choice-list', v: 'tiles', title: 'Room', items: [{ icon: 'bed', title: 'Bedroom', on: true }, { icon: 'sofa', title: 'Living room' }, { icon: 'utensils', title: 'Kitchen' }, { icon: 'bath', title: 'Bathroom' }] },
        { c: 'choice-list', v: 'radio', title: 'How much light', items: [{ title: 'Bright, no direct sun', on: true }, { title: 'Direct sun' }, { title: 'Shade' }] },
        { c: 'button-bar', button: { title: 'Add Sven', to: '@plants' } }]],
      ['welcome', 'start', 'Welcome', 'Explain the app in one sentence', [
        { c: 'onboarding', v: 'full', img: P.ivy, title: 'Plants that stay alive', text: 'Sprout tells you who needs water today, and how much.', value: 1, max: 3 },
        { c: 'button-bar', v: 'stacked', button: { title: 'Add my first plant', to: '@photo' }, button2: { title: 'I have an account', to: '@home' } }]],
      ['reminders', 'start', 'Reminders', 'Choose when to be reminded', [
        { c: 'nav-bar', v: 'plain', title: 'Reminders', back: true },
        { c: 'switch-list', v: 'card', items: [{ icon: 'droplet', title: 'Watering', text: 'On the day it is due', on: true }, { icon: 'cloud', title: 'Misting', text: 'Twice a week', on: true }, { icon: 'sun', title: 'Turn to the light', text: 'Once a month' }] },
        { c: 'time-slots', title: 'Remind me at', items: [{ title: '7:30' }, { title: '8:00', on: true }, { title: '9:00' }, { title: '18:00' }, { title: '19:30' }, { title: '21:00' }] },
        { c: 'button-bar', button: { title: 'Save', to: '@home' } }]]] })
}

// ------------------------------------------------------------------ Stride
{
  const T = [['home', 'home', 'Today'], ['week', 'calendar', 'Plan'], ['progress', 'chart', 'Progress']]
  APPS.push({ id: 'example-stride', name: 'Stride', about: 'A running coach: today’s run, live pace while you run, and how the training is going.', for: 'people training for their first half marathon',
    brand: look('bold', { tok: { x: { link: '#c8f031' } } }), tabs: ['home', 'week', 'progress'],
    facts: ['Leo trains for a half marathon on 28 March', 'This week: 28 km planned, 11 km done', 'Tuesday 5 km, Wednesday 6 km, Friday 5 km, Sunday 12 km', 'Today is Friday 8 January', 'Easy pace is about 5:35 per km'],
    flows: [{ id: 'run', name: 'Run today', goal: 'Someone starts today’s run, sees the pace and saves the result' }, { id: 'train', name: 'Training', goal: 'Someone follows the week and sees that the training works' }],
    screens: [
      ['home', 'run', 'Today', 'See today’s run and start it', [
        { c: 'nav-bar', v: 'large', title: 'Friday', text: '11 weeks to race day' },
        { c: 'card', v: 'cover', img: pic('road-1', 'tree lined road'), title: 'Easy 5 km', text: 'About 28 minutes, flat', badge: 'Today', to: '@ready' },
        { c: 'progress-ring', v: 'card', title: 'This week', value: 11, max: 28, text: '17 km to go' },
        { c: 'stats', items: [{ value: '5:38', title: 'pace per km' }, { value: '142', title: 'heart rate' }, { value: '2', title: 'runs' }] },
        { c: 'list', title: 'Next', items: [{ icon: 'mountain', title: 'Sunday, long run', text: 'Slow, 6:00 per km', value: '12 km', to: '@week' }] },
        bar(T, 'home')]],
      ['ready', 'run', 'Easy 5 km', 'Check the route before the start', [
        { c: 'nav-bar', v: 'plain', title: 'Easy 5 km', back: true },
        { c: 'map', v: 'route', title: 'River loop' },
        { c: 'info-tiles', items: [{ icon: 'route', title: 'Distance', value: '5.0 km' }, { icon: 'timer', title: 'Pace', value: '5:35' }, { icon: 'mountain', title: 'Climb', value: '24 m' }, { icon: 'cloud', title: 'Dry until 11', value: '6°' }] },
        { c: 'switch-list', items: [{ icon: 'mic', title: 'Voice coach', text: 'Pace every kilometre', on: true }, { icon: 'pause', title: 'Pause at crossings', on: true }] },
        { c: 'button-bar', button: { title: 'Start run', to: '@live' } }]],
      ['live', 'run', 'Running', 'Pace, distance and time at a glance while running', [
        { c: 'nav-bar', v: 'center', title: 'River loop' },
        { c: 'stat-card', v: 'brand', title: 'Pace per km', value: '5:33', text: 'Right on target' },
        { c: 'stats', v: 'two', items: [{ value: '3.12', title: 'kilometres' }, { value: '17:19', title: 'time' }, { value: '146', title: 'heart rate' }, { value: '1.88', title: 'km to go' }] },
        { c: 'map', v: 'route', title: 'Turn left at the bridge' },
        { c: 'button-bar', button: { title: 'Pause' }, button2: { title: 'Finish', to: '@done' } }]],
      ['done', 'run', 'Run finished', 'Show how the run went', [
        { c: 'nav-bar', v: 'large', title: 'Nice and steady', text: 'River loop, Friday 8 January' },
        { c: 'stats', items: [{ value: '5.02', title: 'kilometres' }, { value: '27:52', title: 'time' }, { value: '5:33', title: 'pace' }] },
        { c: 'table', title: 'Every kilometre', head: 'Km|Pace|Heart', items: [['1', '5:41|138'], ['2', '5:36|143'], ['3', '5:33|146'], ['4', '5:30|149'], ['5', '5:26|153']].map(([title, value]) => ({ title, value })) },
        { c: 'mood-picker', title: 'How did it feel?', items: [['angry', 'Awful'], ['sad', 'Hard'], ['okay', 'Okay'], ['happy', 'Good'], ['great', 'Great']].map(([icon, title], i) => ({ icon, title, on: i === 3 })) },
        { c: 'button-bar', button: { title: 'Save run', to: '@home' } }]],
      ['week', 'train', 'Plan', 'The runs of this week', [
        { c: 'nav-bar', v: 'large', title: 'This week', text: '28 km in four runs' },
        { c: 'date-strip', items: [['Tue', 5], ['Wed', 6], ['Thu', 7], ['Fri', 8], ['Sat', 9], ['Sun', 10]].map(([title, value]) => ({ title, value, on: value === 8 })) },
        { c: 'list', items: [{ icon: 'running', title: 'Tuesday, easy', text: 'Done, 5:39 per km', value: '5 km' }, { icon: 'timer', title: 'Wednesday, intervals', text: 'Done, 6 times 400 m', value: '6 km' }, { icon: 'running', title: 'Today, easy', text: 'River loop', value: '5 km', badge: 'Next', to: '@ready' }, { icon: 'moon', title: 'Saturday, rest', text: 'A walk is fine' }, { icon: 'mountain', title: 'Sunday, long run', text: 'Slow, 6:00 per km', value: '12 km' }] },
        { c: 'alert', v: 'info', icon: 'moon', title: 'Sleep before Sunday', text: 'Your longest run so far this winter.' },
        bar(T, 'week')]],
      ['progress', 'train', 'Progress', 'How the training is going', [
        { c: 'nav-bar', v: 'large', title: 'Progress' },
        { c: 'tabs', items: [{ title: 'Month', on: true }, { title: '3 months' }, { title: 'Year' }] },
        { c: 'bar-chart', title: 'Last 4 weeks', value: '84.4 km', items: [{ title: '14 Dec', value: 22 }, { title: '21 Dec', value: 25 }, { title: '28 Dec', value: 26.4 }, { title: 'Now', value: 11, on: true }] },
        { c: 'line-chart', title: 'Easy pace', value: '5:35', text: '19 seconds faster since November', items: [['Nov', 354], ['', 350], ['Dec', 346], ['', 341], ['Jan', 335]].map(([title, value]) => ({ title, value })) },
        { c: 'achievements', title: 'Badges', items: [{ icon: 'fire', title: '6 weeks', on: true }, { icon: 'sun', title: 'Early bird', on: true }, { icon: 'trophy', title: '15 km run' }] },
        bar(T, 'progress')]]] })
}

// ------------------------------------------------------------------ Tally
{
  const T = [['home', 'home', 'Home'], ['group', 'users', 'Flat 12'], ['activity', 'clock', 'Activity']]
  APPS.push({ id: 'example-tally', name: 'Tally', about: 'Split shared bills with flatmates and friends, see who owes what, and settle up.', for: 'flatmates who share groceries, bills and pizza',
    brand: look('bubble'), tabs: ['home', 'group', 'activity'],
    facts: ['Mina lives in Flat 12 with Theo, Priya and Jonas', 'Groceries £48.00, paid by Mina', 'Internet £32.00, paid by Theo', 'Cleaning £14.00, paid by Priya', 'The flat owes Mina £24.50: Jonas £12.00, Priya £8.50, Theo £4.00', 'Mina owes Omar £18.00 for Lisbon'],
    flows: [{ id: 'split', name: 'Split a bill', goal: 'Someone adds a bill and splits it with the flat' }, { id: 'settle', name: 'Settle up', goal: 'Someone pays back a friend and sees what happened lately' }],
    screens: [
      ['home', 'split', 'Home', 'See the balance over all groups', [
        { c: 'nav-bar', v: 'profile', user: 'Mina Alder', title: 'Hi Mina', items: [{ icon: 'bell', to: '@activity' }] },
        { c: 'balance', v: 'brand', title: 'You get back', value: '£6.50', text: 'Owed £24.50, you owe £18.00', items: [{ icon: 'plus', title: 'Add bill', to: '@amount' }, { icon: 'send', title: 'Settle', to: '@settle' }] },
        { c: 'list', title: 'Groups', items: [{ icon: 'home', title: 'Flat 12', text: '4 people', value: '+£24.50', to: '@group' }, { icon: 'plane', title: 'Lisbon trip', text: '3 people', value: '-£18.00', to: '@settle' }] },
        { c: 'banner', v: 'tint', title: 'Rent is due on Friday', text: 'Tally can split it every month.', button: { title: 'Set it up', to: '@amount' } },
        bar(T, 'home')]],
      ['group', 'split', 'Flat 12', 'What the flat spent and who owes what', [
        { c: 'nav-bar', v: 'large', title: 'Flat 12', items: [{ icon: 'plus', to: '@amount' }] },
        { c: 'split-bar', title: 'You get back', value: '£24.50', items: [{ title: 'Jonas', value: '£12.00' }, { title: 'Priya', value: '£8.50' }, { title: 'Theo', value: '£4.00' }] },
        { c: 'list', title: 'January', items: [{ icon: 'cart', title: 'Groceries', text: 'You paid £48.00', value: '+£36.00' }, { icon: 'wifi', title: 'Internet', text: 'Theo paid £32.00', value: '-£8.00' }, { icon: 'sparkles', title: 'Cleaning', text: 'Priya paid £14.00', value: '-£3.50' }] },
        { c: 'button', v: 'soft', icon: 'bell', title: 'Remind everyone' },
        bar(T, 'group')]],
      ['amount', 'split', 'Add a bill', 'Type how much was paid', [
        { c: 'nav-bar', v: 'plain', title: 'Add a bill', back: true },
        { c: 'amount', title: 'Pizza night', value: '£36.00', text: 'Flat 12, paid by you' },
        { c: 'chips', items: [{ icon: 'pizza', title: 'Food', on: true }, { icon: 'home', title: 'Home' }, { icon: 'car', title: 'Travel' }] },
        { c: 'keypad', v: 'plain' },
        { c: 'button-bar', button: { title: 'Next', to: '@share' } }]],
      ['share', 'split', 'Who was in?', 'Choose who shares the bill', [
        { c: 'nav-bar', v: 'plain', title: 'Who was in?', back: true },
        { c: 'tabs', v: 'segment', items: [{ title: 'Equally', on: true }, { title: 'By amount' }, { title: 'By share' }] },
        { c: 'choice-list', v: 'check', items: [{ title: 'You', text: 'Paid £36.00', value: '£9.00', on: true }, { title: 'Theo', value: '£9.00', on: true }, { title: 'Priya', value: '£9.00', on: true }, { title: 'Jonas', value: '£9.00', on: true }] },
        { c: 'details', v: 'card', items: [{ title: 'Your share', value: '£9.00' }, { title: 'You get back', value: '£27.00' }] },
        { c: 'button-bar', button: { title: 'Split £36.00', to: '@added' } }]],
      ['added', 'split', 'Bill added', 'Confirm the split', [
        { c: 'success', v: 'brand', title: 'Split four ways', text: 'Theo, Priya and Jonas each owe you £9.00 for pizza night.' },
        { c: 'button-bar', button: { title: 'Done', to: '@group' } }]],
      ['settle', 'settle', 'Settle up', 'Pay back what is owed', [
        { c: 'nav-bar', v: 'plain', title: 'Settle up', back: true },
        { c: 'contact', v: 'card', title: 'Omar Haddad', text: 'Lisbon trip' },
        { c: 'details', v: 'card', title: 'What it was for', items: [{ icon: 'car', title: 'Airport taxi', value: '£11.00' }, { icon: 'utensils', title: 'Lunch in Alfama', value: '£7.00' }] },
        { c: 'choice-list', v: 'cards', title: 'Pay with', items: [{ icon: 'bank', title: 'Bank transfer', text: 'Arrives in seconds', on: true }, { icon: 'cash', title: 'I paid in cash', text: 'Only marks it as paid' }] },
        { c: 'button-bar', v: 'price', title: 'To Omar', value: '£18.00', button: { title: 'Pay', to: '@paid' } }]],
      ['paid', 'settle', 'Paid', 'Confirm the payment', [
        { c: 'success', title: 'You and Omar are even', text: '£18.00 is on its way. Lisbon trip is settled.' },
        { c: 'button-bar', button: { title: 'Back home', to: '@home' } }]],
      ['activity', 'settle', 'Activity', 'What happened lately', [
        { c: 'nav-bar', v: 'large', title: 'Activity' },
        { c: 'notifications', title: 'Today', items: [{ icon: 'cart', title: 'You added Groceries', text: 'Everyone owes you £12.00', value: '18:40', on: true, to: '@group' }, { icon: 'sparkles', title: 'Priya added Cleaning', text: 'Your share is £3.50', value: '9:15', on: true, to: '@group' }] },
        { c: 'notifications', title: 'Earlier', items: [{ icon: 'wifi', title: 'Theo added Internet', text: 'Your share is £8.00', value: 'Mon', to: '@group' }, { icon: 'plane', title: 'Omar added Lunch', text: 'Your share is £7.00', value: 'Sun', to: '@settle' }] },
        bar(T, 'activity')]]] })
}

// ------------------------------------------------------------------ Table Nine
{
  const T = [['home', 'compass', 'Discover'], ['saved', 'heart', 'Saved'], ['bookings', 'calendar', 'Bookings']], R = { green: pic('restaurant-1', 'plate of salad'), marlow: pic('restaurant-3', 'bright cafe'), room: pic('restaurant-2', 'dinner plate with wine'), pasta: pic('pasta-1', 'pasta with herbs'), salmon: pic('salmon-1', 'grilled salmon'), dessert: pic('dessert-1', 'raspberry cake') }
  APPS.push({ id: 'example-table-nine', name: 'Table Nine', about: 'Find a good restaurant nearby and book a table in three taps.', for: 'people who want to eat out well this weekend',
    brand: look('editorial'), tabs: ['home', 'saved', 'bookings'],
    facts: ['Osteria Lume: Italian, Orchard Street 9, 4.8 from 214 guests', 'Booking: Saturday 9 January, 19:30, 2 guests', 'Free to cancel until 15:00 on the day', 'The kitchen closes at 22:30'],
    flows: [{ id: 'book', name: 'Book a table', goal: 'Someone finds a restaurant and books a table' }, { id: 'mine', name: 'My tables', goal: 'Someone finds the tables and places they kept' }],
    screens: [
      ['home', 'book', 'Discover', 'Find a restaurant for the weekend', [
        { c: 'nav-bar', v: 'center', title: 'Table Nine', items: [{ icon: 'search' }] },
        { c: 'heading', v: 'large', title: 'This weekend, near you', text: 'Tables for two around 19:30' },
        { c: 'card', v: 'cover', img: R.room, title: 'Osteria Lume', text: 'Handmade pasta, candlelight', badge: '4.8', to: '@place' },
        { c: 'carousel', v: 'plain', title: 'New this month', items: [{ img: R.marlow, title: 'Marlow’s', text: 'All day kitchen', to: '@place' }, { img: R.salmon, title: 'Salt Pier', text: 'Fish and fire', to: '@place' }, { img: R.dessert, title: 'Petit Four', text: 'Only desserts', to: '@place' }] },
        bar(T, 'home')]],
      ['place', 'book', 'Osteria Lume', 'Decide whether this is the right place', [
        { c: 'nav-bar', v: 'overlay', back: true, items: [{ icon: 'heart' }] },
        { c: 'hero', v: 'cover', img: R.room, title: 'Osteria Lume', text: 'Italian, Orchard Street 9' },
        { c: 'text', text: 'Twelve tables, one long menu on a chalkboard and pasta rolled every afternoon.' },
        { c: 'list', title: 'From the kitchen', items: [{ img: R.pasta, title: 'Pappardelle', text: 'Sage and brown butter', value: '£16' }, { img: R.salmon, title: 'Grilled salmon', text: 'Lemon, sesame', value: '£21' }, { img: R.dessert, title: 'Raspberry torta', text: 'With cream', value: '£8' }] },
        { c: 'quote', text: 'The kind of place you tell only good friends about.', title: 'Helen, March' },
        { c: 'button-bar', button: { title: 'Find a table', to: '@time' } }]],
      ['time', 'book', 'Choose a time', 'Pick the day, guests and time', [
        { c: 'nav-bar', v: 'plain', title: 'When and how many?', back: true },
        { c: 'date-strip', title: 'January', items: [['Thu', 7], ['Fri', 8], ['Sat', 9], ['Sun', 10], ['Mon', 11]].map(([title, value]) => ({ title, value, on: value === 9 })) },
        { c: 'stepper', title: 'Guests', value: 2 },
        { c: 'time-slots', title: 'Dinner', items: ['18:00', '18:30', '19:30', '20:00', '20:45', '21:15'].map(title => ({ title, on: title === '19:30' })) },
        { c: 'chips', v: 'wrap', title: 'Where would you like to sit?', items: [{ title: 'By the window', on: true }, { title: 'At the bar' }, { title: 'Quiet corner' }] },
        { c: 'button-bar', button: { title: 'Continue', to: '@review' } }]],
      ['review', 'book', 'Check and book', 'Check everything before booking', [
        { c: 'nav-bar', v: 'plain', title: 'One last look', back: true },
        { c: 'card', v: 'side', img: R.room, title: 'Osteria Lume', text: 'Orchard Street 9' },
        { c: 'details', items: [{ icon: 'calendar', title: 'Day', value: 'Sat 9 January' }, { icon: 'clock', title: 'Time', value: '19:30' }, { icon: 'users', title: 'Guests', value: '2' }, { icon: 'chair', title: 'Table', value: 'By the window' }] },
        { c: 'field', kind: 'area', title: 'A note for the kitchen', hint: 'Allergies, a birthday, a pram' },
        { c: 'text', v: 'small', text: 'Nothing to pay now. Free to cancel until 15:00 on the day.' },
        { c: 'button-bar', button: { title: 'Book the table', to: '@booked' } }]],
      ['booked', 'book', 'Booked', 'The booking to show at the door', [
        { c: 'nav-bar', v: 'center', title: 'See you Saturday' },
        { c: 'ticket', v: 'event', badge: 'Booked', title: 'Osteria Lume', text: 'Orchard Street 9', items: [{ title: 'Day', value: 'Sat 9 Jan' }, { title: 'Time', value: '19:30' }, { title: 'Guests', value: '2' }] },
        { c: 'button-row', v: 'stacked', button: { title: 'Add to calendar' }, button2: { title: 'Invite a guest' } },
        { c: 'button-bar', button: { title: 'Done', to: '@bookings' } }]],
      ['bookings', 'mine', 'Bookings', 'Coming and past tables', [
        { c: 'nav-bar', v: 'large', title: 'Your tables' },
        { c: 'event', value: '9', badge: 'Jan', title: 'Osteria Lume', text: '19:30, 2 guests', to: '@booked' },
        { c: 'list', title: 'Been there', items: [{ img: R.marlow, title: 'Marlow’s', text: '19 December, 4 guests', value: 'Again', to: '@time' }, { img: R.green, title: 'Green Room', text: '2 December, 2 guests', value: 'Again', to: '@time' }] },
        bar(T, 'bookings')]],
      ['saved', 'mine', 'Saved', 'Places to try later', [
        { c: 'nav-bar', v: 'large', title: 'Saved' },
        { c: 'grid', v: 'plain', items: [{ img: R.salmon, title: 'Salt Pier', text: 'Fish and fire', to: '@place' }, { img: R.dessert, title: 'Petit Four', text: 'Only desserts', to: '@place' }, { img: R.marlow, title: 'Marlow’s', text: 'All day kitchen', to: '@place' }, { img: R.green, title: 'Green Room', text: 'Mostly vegetables', to: '@place' }] },
        bar(T, 'saved')]]] })
}

// ------------------------------------------------------------------ Fernway: the hand-made sample that the online copy opens with
{
  const S = load('sample.js', 'SAMPLE', { KIT: { use() {}, screen: P => P } })()
  const why = { home: 'Find a walk for the weekend', detail: 'Decide whether this walk fits', date: 'Pick the day, the start and the people', review: 'Check before booking', done: 'Confirm the booking', welcome: 'Explain the app in one sentence', level: 'Learn how far someone likes to walk', saved: 'Walks to keep for later', profile: 'Settings and help' }
  APPS.push({ id: 'example-fernway', name: S.name, about: S.about, for: 'people who like to walk with a guide', brand: S.brand, tabs: ['home', 'saved', 'profile'], facts: ['Harrow Ridge loop: 11 km, 4 hours, £18, Saturday 9 January at 8:30', 'Tomas Reid is the guide'], flows: [{ id: 'main', name: 'Book a walk', goal: 'Someone picks a walk, a day and books it' }, { id: 'first', name: 'First run', goal: 'Someone new understands the app and says how far they walk' }, { id: 'me', name: 'Saved and profile', goal: 'Someone finds saved walks and settings' }], screens: S.screens.map(s => [s.id, s.flow, s.name, why[s.id] || '', s.html]) })
}
process.stdout.write(JSON.stringify(APPS))
