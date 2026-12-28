// Each scenario: the tape, the second it opens at, the second it ends, and what is made up on top.
// `at` is IST. `fault` starts `after` seconds after the page opens and can be repeated with ?every=N.
export const SCENARIOS={
  flat:       {tape:'orb', at:'09:53:10', to:'09:59:50', say:'flat, waiting for a signal'},
  pending:    {tape:'orb', at:'09:59:50', to:'10:03:00', pending:12, say:'signal, order pending for 12 s (made longer: it was 0.2 s), then the purchase'},
  held_win:   {tape:'orb', at:'10:14:00', to:'10:26:40', say:'Opening range put held, winning'},
  held_lose:  {tape:'ce',  at:'11:56:00', to:'12:15:50', say:'Pullback call held, losing'},
  full_apex:  {tape:'apex',at:'09:28:25', to:'09:47:30', say:'whole Pullback trade, signal to sale (+)'},
  full_orb:   {tape:'orb', at:'09:59:40', to:'10:28:30', say:'whole Opening range trade, signal to sale (+)'},
  full_loss:  {tape:'loss',at:'11:06:25', to:'11:12:30', say:'whole Pullback trade, signal to sale (-), four minutes'},
  sale:       {tape:'orb', at:'10:26:10', to:'10:28:30', say:'the last 38 s of a held trade, the sale, then flat'},
  old_book:   {tape:'orb', at:'10:14:00', to:'10:26:40', src:'ts_c20_9y', say:'the same trade said to come from an old book (Leader)'},
  gap3:       {tape:'orb', at:'10:14:00', to:'10:26:40', fault:'gap', secs:3, after:15, say:'held, the feed sends nothing for 3 s'},
  gap20:      {tape:'orb', at:'10:14:00', to:'10:26:40', fault:'gap', secs:20, after:15, say:'held, the feed sends nothing for 20 s'},
  stall:      {tape:'orb', at:'10:14:00', to:'10:26:40', fault:'stall', secs:12, after:15, say:'held, the gateway sends nothing for 12 s'},
  engine_stall:{tape:'orb',at:'10:14:00', to:'10:26:40', fault:'engine', secs:12, after:15, say:'held, the engine publishes nothing for 12 s, the gateway still beats'},
  clock2:     {tape:'orb', at:'10:14:00', to:'10:26:40', skew:-2, say:'held, laptop clock 2 s slow'},
  clock6:     {tape:'orb', at:'10:14:00', to:'10:26:40', skew:-6, say:'held, laptop clock 6 s slow'},
  observer_off:{tape:'orb',at:'10:14:00', to:'10:26:40', observer:false, say:'held, the observer worker is stopped'},
  no_files:   {tape:'orb', at:'10:14:00', to:'10:26:40', files:false, say:'held, every side file is missing'},
  closed:     {tape:'ce',  at:'12:17:00', to:'12:17:59', closed:true, say:'after the close, flat'},
};
