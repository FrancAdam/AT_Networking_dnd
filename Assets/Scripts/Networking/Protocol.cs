using UnityEngine;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;


public static class Protocol
{
    public const string Login = "login";
    public const string LoginOk = "login_ok";
    public const string Message = "message";
    public const string Disconnect = "disconnect";
    public const string UserJoined = "user_joined";
    public const string UserLeft = "user_left";
    public const string Error = "error";
    public const string SendState = "send_state";
    public const string MoveToken = "move_token";

    /// <summary>
    /// This method is used to create a Json request
    /// </summary>
    /// <param name="action">
    /// Predefine action tag that must be recognized by the server, defines
    /// how the "data" will be processed
    /// </param>
    /// <param name="data">
    /// actual data e.g. message or username and password or data about the state of the game
    /// </param>
    /// <returns></returns>
    public static string MakeReq(string action, object data = null, bool debug = false)
    {
        if (data == null) // TODO: somehow check for correct filetype on data
        {
            Debug.Log($"WARNING: data for action: {action} was either empty or wrong type. " +
                      $"Data: {data} Type: {typeof(object)}");
            data = new JObject();
        }

        var msg = new JObject
        {
            ["action"] = action,
            ["data"] = JObject.FromObject(data)
        };
        if (debug)
        {
            Debug.Log($"DEBUG: MakeReq returns: {msg.ToString(Formatting.None)}");
        }
        return msg.ToString(Formatting.None);
    }
    /// <summary>
    /// This method is for parsing Json requests
    /// </summary>
    /// <param name="raw"> Raw JSON that was received</param>
    /// <param name="action"> Parsed action. OUT -> returns it</param>
    /// <param name="data"> Parsed Data/Message. OUT -> returns it</param>
    /// <param name="debug"> Debug mode on or off? Should it print the raw json in console?</param>
    /// <returns> true if parsed, false if exception thrown </returns>
    public static bool TryParseReq(string raw, out string action, out JObject data, bool debug = false)
    {
        action = null;
        data = null;

        try
        {
            var msg = JObject.Parse(raw);
            action = (string)msg["action"];
            data = msg["data"] as JObject ?? new JObject();
            return action != null;
        }
        catch (JsonException)
        {
            Debug.Log($"ERROR: When trying to parse a JSON");
            return false;
        }
    }
}
