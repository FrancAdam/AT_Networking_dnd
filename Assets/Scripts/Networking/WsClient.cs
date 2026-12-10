using System;
using System.Text;
using System.Threading.Tasks;
using NativeWebSocket;
using Newtonsoft.Json.Linq;
using UnityEngine;

// Unity version of ws_api_connection from ws_utils.py
// Put on one GameObject; other scripts use its events
public class WsClient : MonoBehaviour
{
    [SerializeField] private bool debug = false;
    
    [Header("Server")]
    [SerializeField] private string host = "localhost";
    [SerializeField] private int port = 8765;

    [Header("Login")]
    [SerializeField] private string username = "UnityPlayer";
    [SerializeField] private string password = "password123";

    [SerializeField] private bool connectOnStart = true; // turn off once connect screen exists

    private WebSocket ws;

    public bool LoggedIn { get; private set; }

    public event Action OnLoggedIn;                 //received login_ok
    public event Action<string> OnLoginFailed;      //reason from the server for login fail
    public event Action<string, JObject> OnAction;  //every message after login - {action, data}

    async void Start()
    {
        if (connectOnStart)
        {
            await Connect();
        }
    }

    /// <summary>
    /// Creates a websocket connection and then assigns all the handle functions
    /// </summary>
    public async Task Connect()
    {
        LoggedIn = false;
        ws = new WebSocket($"ws://{host}:{port}");
        
        // assigning functions to events -> when X happens to Y
        ws.OnOpen += HandleOpen; // not HandleOpen(), because that would run immediately
        ws.OnMessage += HandleMessage;
        ws.OnError += HandleError;
        ws.OnClose += HandleClose;

        await ws.Connect(); // Code only proceeds past this line after ws closes
    }
    
    /// <summary>
    /// handler for open -> sends a login packet
    /// </summary>
    async void HandleOpen()
    {
        Debug.Log("Socket open, sending login");
        await Send(Protocol.Login, new { username, password });
    }
    
    /// <summary>
    /// Equivalent of listen. Listens for incoming messages
    /// </summary>
    /// <param name="bytes">
    /// Raw incoming message
    /// </param>
    void HandleMessage(byte[] bytes)
    {
        string raw = Encoding.UTF8.GetString(bytes);

        if (debug)
        {
            Debug.Log($"Raw message: {raw}");
        }
        
        if (!Protocol.TryParseReq(raw, out string action, out JObject data, debug))
        {
            Debug.Log($"Failed parsing message");
            
            return;
        }

        if (!LoggedIn)
        {
            if (action == Protocol.LoginOk)
            {
                LoggedIn = true;
                Debug.Log("Logged in");
                OnLoggedIn?.Invoke(); // call the event
            }
            else if (action == Protocol.Error)
            {
                string reason = (string)data["message"];
                Debug.Log($"Login rejected: {reason}");
                OnLoginFailed?.Invoke(reason); // invoke event
            }
            return;
        }

        OnAction?.Invoke(action, data);
    }

    void HandleError(string error)
    {
        Debug.Log($"ERROR: Websocket error: {error}");
    }

    void HandleClose(WebSocketCloseCode code)
    {
        LoggedIn = false;
        Debug.Log($"Connection closed: {code}");
    }

    /// <summary>
    /// send_action() equivalent from ws_api_connection
    /// </summary>
    /// <param name="action">
    /// What type of action is being sent
    /// </param>
    /// <param name="data">
    /// What is the actual data for the action
    /// </param>
    public async Task Send(string action, object data = null)
    {
        if (ws == null || ws.State != WebSocketState.Open)
        {
            Debug.Log($"WARNING: Can't send {action}: not connected or ws null. ws: {ws}");
            return;
        }

        await ws.SendText(Protocol.MakeReq(action, data, debug));
    }

    public async Task Disconnect()
    {
        if (ws != null && ws.State == WebSocketState.Open)
        {
            await Send(Protocol.Disconnect);
            await ws.Close();
        }
    }

    async void OnApplicationQuit()
    {
        await Disconnect();
    }
}
