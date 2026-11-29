using Newtonsoft.Json.Linq;
using UnityEngine;

// Temporary test script: logs everything the server sends.
// Later, replace the switch with real scene logic (spawn / move objects).
public class NetTest : MonoBehaviour
{
    [SerializeField] WsClient net;

    void OnEnable()
    {
        net.OnLoggedIn += HandleLoggedIn;
        net.OnLoginFailed += HandleLoginFailed;
        net.OnAction += HandleAction;
    }

    void OnDisable()
    {
        net.OnLoggedIn -= HandleLoggedIn;
        net.OnLoginFailed -= HandleLoginFailed;
        net.OnAction -= HandleAction;
    }

    void HandleLoggedIn() => Debug.Log("NetTest: login OK");

    void HandleLoginFailed(string reason) => Debug.Log($"NetTest: login failed: {reason}");

    void HandleAction(string action, JObject data)
    {
        switch (action)
        {
            case Protocol.Message:
                Debug.Log($"{(string)data["username"]}: {(string)data["text"]}");
                break;
            case Protocol.UserJoined:
                Debug.Log($"* {(string)data["username"]} joined");
                break;
            case Protocol.UserLeft:
                Debug.Log($"* {(string)data["username"]} left");
                break;
            case Protocol.Error:
                Debug.LogWarning($"Server error: {(string)data["message"]}");
                break;
            default:
                Debug.Log($"Unhandled action '{action}': {data}");
                break;
        }
    }

    // In Play mode: right-click the NetTest component header > "Send Test Message"
    [ContextMenu("Send Test Message")]
    async void SendTestMessage()
    {
        await net.Send(Protocol.Message, new { text = "hello from Unity" });
    }
}