"""Original normal route through FUNNEL for bounded force observations."""
from fixtures.spikes_lower import SpikesLower


class SpikesNativeForce(SpikesLower):
    def checkpoint(self,message,*args,**kwargs):
        super().checkpoint(message,*args,**kwargs)
        if message=='at the original east FUNNEL portal':
            self.observed_funnel=True

    def control(self,frame):
        keys=super().control(frame)
        return None if getattr(self,'observed_funnel',False) else keys


control=SpikesNativeForce().control
