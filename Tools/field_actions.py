"""Create the interactive props after the fixed equipment has been surveyed."""
from field_tasks import compile_actions
def layout(site):
    from actions_auto import AUTO
    from actions_machine import MACHINE
    from actions_reclaim import RECLAIM
    from actions_food import FOOD
    from actions_chem import CHEM
    from actions_ship import SHIP
    planned={**AUTO,**MACHINE,**RECLAIM,**FOOD,**CHEM,**SHIP}
    assert sorted(planned)==list(range(1,25))
    compile_actions(site,planned)
