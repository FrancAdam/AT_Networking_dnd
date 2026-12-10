using System.Collections.Generic;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using UnityEngine;

/// <summary>
/// Logic for the send_state action
/// </summary>
public class StateSync : MonoBehaviour
{
    [SerializeField] private WsClient net;

    private readonly Dictionary<string, SyncedObject> _objects = new Dictionary<string, SyncedObject>();

    void Awake()
    {
        foreach (SyncedObject obj in FindObjectsByType<SyncedObject>(FindObjectsSortMode.None))
        {
            if (_objects.ContainsKey(obj.id))
            {
                Debug.Log($"WARNING: Duplicate SyncedObject id '{obj.id}' on '{obj.name}', ignoring it");
                continue;
            }

            _objects[obj.id] = obj;
        }

        Debug.Log($"StateSync tracking {_objects.Count} objects");
    }

    private void OnEnable()
    {
        net.OnAction += HandleAction;
    }

    private void OnDisable()
    {
        net.OnAction -= HandleAction;
    }

    // --- sending ---
    
    [ContextMenu("Send State")] // allows me to run this method through the inspector (right-click)
    public async void SendState() // TODO: tidy up async void methods
    {
        var states = new List<ObjectState>();
        foreach (SyncedObject obj in _objects.Values)
        {
            states.Add(obj.ToState());
        }
        // "data" must be a JSON object, so list goes inside a key called "objects"
        await net.Send(Protocol.SendState, new { objects = states });
    }
    
    // --- receiving ---
    void HandleAction(string action, JObject data)
    {
        if (action != Protocol.SendState)
        {
            return; // not meant to be handled by this script
        }

        var list = data["objects"] as JArray;
        if (list == null)
        {
            Debug.Log($"WARNING: send_state message has no 'objects' list");
            return;
        }

        foreach (JToken token in list)
        {
            try
            {
                ObjectState state = token.ToObject<ObjectState>();
                if (state != null && _objects.TryGetValue(state.id, out SyncedObject obj))
                {
                    obj.ApplyState(state);
                }
                else
                {
                    Debug.LogWarning($"WARNING: send_state - no local object with id '{state?.id}'");
                }
            }
            catch (JsonException e)
            {
                Debug.LogWarning($"WARNING: send_state - bad object entry: {e.Message}");
            }
        }
    }
}
