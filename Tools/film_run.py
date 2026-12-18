"""Compile all captioned re-enactments into independent, seekable runtime tracks."""
from film_core import *
from film_auto import repair,press,roll,condensate
from film_reclaim import belt,deck,shock,drums
from film_food import bags,rolls,washdown,skylight
from film_machine import scope,lathe,dispatch,stove
from film_chem import fill,silo,opening,transformer
from film_ship import fixture,leads,crane,bottles
def render():
    world.begin('Shots',[0,0,1,1],[0,0,0])
    world.d['sequences']={}
    for shoot in [repair,press,roll,condensate,belt,deck,shock,drums,bags,rolls,washdown,skylight,scope,lathe,dispatch,stove,fill,silo,opening,transformer,fixture,leads,crane,bottles]:
        shoot()
    world.end()
if __name__=='__main__':
    render()
