# Returning from an earned-map bonus

On the assembled N64 frontend, collecting every treasure in an ordinary stage makes its bonus available from the results and from that stage's map icon. A restricted stage cannot enter the round. The frontend keeps the owning stage and earned map score while the timed round is active. Retry starts a fresh bonus timer. Declining retry returns to the owner's map. Each bonus has a separate Controller Pak name.

An 8 MiB ares test supplied a synthetic perfect Temple result (84/84) to the ordinary results function. Controller input then opened the earned map, selected Temple's bonus, entered BOUNCE and let its real 60-second timer expire. Retry restored one hat and a full timer. The second timeout returned to Temple's map, where ordinary input selected Cat Caves and entered SEEYA with three hats. The run ended after 3,786 presented frames. It verifies bonus routing and two complete real timer runs. Earning that 84/84 through ordinary Temple collection is still open.

Separately, ordinary inputs on the native Mac reference and portable core collected CANNY's hidden opening gem and returned to the shaft. Both entered NGCAVE with 1/84 treasure, full health, three hats and 1,000 points. Private reference data and recordings are in the earned-bonus-map worktree under build/native/canyon-gem and build/bonus/canyon-return.

The earlier nine direct bonus runs and the three perfect cartridge routes (BOUNCE, WHIRL and TOP) are documented in [bonus stages](../bonus-stages/RESULT.md). Physical console checks remain pending.
