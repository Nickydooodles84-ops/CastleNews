#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "CNGraphLibrary.generated.h"

class UEdGraph;
class UEdGraphNode;

/** Anim state machine editing for editor Python (unreal.CNGraphLibrary). */
UCLASS()
class UCNGraphLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** The graph inside a state machine node. */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static UEdGraph* GetStateMachineGraph(UEdGraphNode* StateMachineNode);

	/** Add a state called Name; its pose graph is GetBoundGraph(result) and holds an Output Animation Pose node. */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static UEdGraphNode* AddState(UEdGraph* StateMachineGraph, const FString& Name, int32 X, int32 Y);

	/** Make State the entry state. */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static bool SetEntryState(UEdGraph* StateMachineGraph, UEdGraphNode* State);

	/** Add a transition From -> To with a crossfade; its rule graph is GetBoundGraph(result). */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static UEdGraphNode* AddTransition(UEdGraphNode* From, UEdGraphNode* To, float CrossfadeSeconds);

	/** The bound graph of a state or transition node. */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static UEdGraph* GetBoundGraph(UEdGraphNode* Node);

	/** All nodes in a graph (any node class). */
	UFUNCTION(BlueprintCallable, Category = "CN|Graph")
	static TArray<UEdGraphNode*> GetGraphNodes(UEdGraph* Graph);
};
