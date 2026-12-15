#include "CNGraphLibrary.h"
#include "AnimGraphNode_StateMachineBase.h"
#include "AnimationStateMachineGraph.h"
#include "AnimStateNode.h"
#include "AnimStateEntryNode.h"
#include "AnimStateTransitionNode.h"
#include "EdGraph/EdGraph.h"
#include "EdGraph/EdGraphSchema.h"
#include "Kismet2/BlueprintEditorUtils.h"

UEdGraph* UCNGraphLibrary::GetStateMachineGraph(UEdGraphNode* StateMachineNode)
{
	UAnimGraphNode_StateMachineBase* N = Cast<UAnimGraphNode_StateMachineBase>(StateMachineNode);
	return N ? N->EditorStateMachineGraph : nullptr;
}

static UEdGraphNode* Spawn(UEdGraph* Graph, UClass* Class, int32 X, int32 Y)
{
	Graph->Modify();
	UEdGraphNode* N = NewObject<UEdGraphNode>(Graph, Class, NAME_None, RF_Transactional);
	Graph->AddNode(N, true, false);
	N->CreateNewGuid();
	N->NodePosX = X;
	N->NodePosY = Y;
	N->PostPlacedNewNode();
	if (N->Pins.Num() == 0) N->AllocateDefaultPins();
	return N;
}

static void Dirty(UEdGraph* Graph)
{
	if (UBlueprint* BP = FBlueprintEditorUtils::FindBlueprintForGraph(Graph))
		FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
}

UEdGraphNode* UCNGraphLibrary::AddState(UEdGraph* StateMachineGraph, const FString& Name, int32 X, int32 Y)
{
	if (!Cast<UAnimationStateMachineGraph>(StateMachineGraph)) return nullptr;
	UAnimStateNode* S = Cast<UAnimStateNode>(Spawn(StateMachineGraph, UAnimStateNode::StaticClass(), X, Y));
	if (S && S->BoundGraph && !Name.IsEmpty()) FBlueprintEditorUtils::RenameGraph(S->BoundGraph, Name);
	Dirty(StateMachineGraph);
	return S;
}

bool UCNGraphLibrary::SetEntryState(UEdGraph* StateMachineGraph, UEdGraphNode* State)
{
	UAnimationStateMachineGraph* G = Cast<UAnimationStateMachineGraph>(StateMachineGraph);
	UAnimStateNodeBase* S = Cast<UAnimStateNodeBase>(State);
	if (!G || !G->EntryNode || !S || !S->GetInputPin()) return false;
	UEdGraphPin* Out = G->EntryNode->GetOutputPin();
	Out->BreakAllPinLinks();
	Out->MakeLinkTo(S->GetInputPin());
	Dirty(G);
	return true;
}

UEdGraphNode* UCNGraphLibrary::AddTransition(UEdGraphNode* From, UEdGraphNode* To, float CrossfadeSeconds)
{
	UAnimStateNodeBase* A = Cast<UAnimStateNodeBase>(From);
	UAnimStateNodeBase* B = Cast<UAnimStateNodeBase>(To);
	if (!A || !B || A->GetGraph() != B->GetGraph()) return nullptr;
	UEdGraph* G = A->GetGraph();
	UAnimStateTransitionNode* T = Cast<UAnimStateTransitionNode>(Spawn(G, UAnimStateTransitionNode::StaticClass(), (A->NodePosX + B->NodePosX) / 2, (A->NodePosY + B->NodePosY) / 2));
	if (!T) return nullptr;
	T->CreateConnections(A, B);
	T->CrossfadeDuration = CrossfadeSeconds;
	Dirty(G);
	return T;
}

UEdGraph* UCNGraphLibrary::GetBoundGraph(UEdGraphNode* Node)
{
	UAnimStateNodeBase* S = Cast<UAnimStateNodeBase>(Node);
	return S ? S->GetBoundGraph() : nullptr;
}

TArray<UEdGraphNode*> UCNGraphLibrary::GetGraphNodes(UEdGraph* Graph)
{
	TArray<UEdGraphNode*> Out;
	if (Graph) for (UEdGraphNode* N : Graph->Nodes) Out.Add(N);
	return Out;
}
