h=load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
bind_input(h,'IA_Interact','Interaction','BPCInteraction',{'Started':'TryInteract'}); bind_input(h,'IA_Shove','Interaction','BPCInteraction',{'Started':'Shove'}); bind_input(h,'IA_Throw','Interaction','BPCInteraction',{'Started':'AimStart','Completed':'AimRelease'}); done(h)
