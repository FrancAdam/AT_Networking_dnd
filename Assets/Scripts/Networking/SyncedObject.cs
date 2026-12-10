using System;
using UnityEngine;

[Serializable]
public class ObjectState
{
    public string id;           // unique id to identify object
    public string sprite;       // sprite name, so others can load in the same sprite
    public float posX, posY;    // position
    public float width, height; // scale/size
    public float rotation;      // rotation
    public bool flipX;          // which way is it facing on x-axis
    public bool flipY;          // flipped upside down?
}


[RequireComponent(typeof(SpriteRenderer))]
public class SyncedObject : MonoBehaviour
{
    public string id; // must be unique

    private SpriteRenderer _spriteRenderer;

    void Reset() // called when added in editor
    {
        id = gameObject.name;
    }

    void Awake()
    {
        _spriteRenderer = GetComponent<SpriteRenderer>();
    }

    /// <summary>
    /// public function that creates an ObjectState variable defined above and assigns all the information
    /// from the game objects that the script is attached and returns it
    /// </summary>
    /// <returns> an ObjectState</returns>
    public ObjectState ToState()
    {
        return new ObjectState()
        {
            id = id,
            sprite = _spriteRenderer.sprite != null ? _spriteRenderer.sprite.name : "No Name Provided",
            posX = Round(transform.position.x),
            posY = Round(transform.position.y),
            width = Round(transform.localScale.x),
            height = Round(transform.localScale.y),
            rotation = Round(transform.eulerAngles.z),
            flipX = _spriteRenderer.flipX,
            flipY = _spriteRenderer.flipY
        };
    }

    /// <summary>
    /// Takes an ObjectState variable and applies it to the object with this script attached to it
    /// </summary>
    /// <param name="state"> A custom above defined ObjectState class</param>
    public void ApplyState(ObjectState state)
    {
        transform.position = new Vector3(state.posX, state.posY, transform.position.z);
        transform.localScale = new Vector3(state.width, state.height, transform.localScale.z);
        transform.rotation = Quaternion.Euler(0f, 0f, state.rotation);
        _spriteRenderer.flipX = state.flipX;
        _spriteRenderer.flipY = state.flipY;
    }
    
    /// <summary>
    /// A rounding method to avoid float noise in JSON packest
    /// </summary>
    /// <param name="x"></param>
    /// <returns></returns>
    static float Round(float x)
    {
        float result = Mathf.Round(x * 100f) / 100f;
        return result;
    }

}
