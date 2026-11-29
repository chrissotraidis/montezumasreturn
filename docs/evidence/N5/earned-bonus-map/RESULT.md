# Returning from an earned-map bonus

On the assembled N64 frontend, collecting every treasure in an ordinary stage makes its bonus available from the results and from that stage's map icon. A restricted stage cannot enter the round. The frontend keeps the owning stage and earned map score while the timed round is active. Retry starts a fresh bonus timer. Declining retry returns to the owner's map. Each bonus has a separate Controller Pak name.

An 8 MiB ares test supplied a synthetic perfect Temple result (84/84) to the ordinary results function. Controller input then opened the earned map, selected Temple's bonus, entered BOUNCE and let its real 60-second timer expire. Retry restored one hat and a full timer. The second timeout returned to Temple's map, where ordinary input selected Cat Caves and entered SEEYA with three hats. The run ended after 3,786 presented frames. It verifies bonus routing and two complete real timer runs. Earning that 84/84 through ordinary Temple collection is still open.

Separately, ordinary inputs on the native Mac reference and portable core collected CANNY's hidden opening gem and returned to the shaft. Both entered NGCAVE with 1/84 treasure, full health, three hats and 1,000 points. Private reference data and recordings are in the earned-bonus-map worktree under build/native/canyon-gem and build/bonus/canyon-return.

The earlier nine direct bonus runs and the three perfect cartridge routes (BOUNCE, WHIRL and TOP) are documented in [bonus stages](../bonus-stages/RESULT.md). Physical console checks remain pending.

## Dragonfly bonus earned from New Game

Gopher64 started with an empty private profile and followed the ordinary controller route from Temple through Cat Caves, Lair and Dragonfly. The 59,093 Dragonfly inputs collected 60/60, defeated the boss and reached WATEND with 54,500 points and one hat. Start selected the unlocked Bonus Round on the results screen. A fresh A press performed the opening jump. All 107 treasures in ANGLES were collected in 3,246 inputs, for 60,000 points and one hat. Returning to the map retained the Dragonfly clear and bonus availability.

The five independent host traces matched all 729 sampled states across 180,547 gameplay inputs. The cartridge emitted ten entry and exit captures. The assembled run finished at presented frame 90,323, with 100,212,736 stereo frames, zero mixer underruns or clipped samples, and zero mismatches in 173,056 audited samples. The earlier all-nine bonus entrance runs cover each round independently. Dragonfly is the first verified uninterrupted ordinary unlock and perfect bonus clear.

To repeat the cartridge diagnostic with private assets, use the `bonus4` mode of `scripts/n64/live_campaign_ending.sh` and supply the five ordered route directories. Gopher64 evidence is under the earned-dragonfly-bonus worktree at `build/earned-start/gopher`.
