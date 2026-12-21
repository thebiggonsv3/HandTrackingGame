using Godot;

public partial class DialogueBox : Panel
{
    // Define the node paths for the dialogue box elements
    [Export] public NodePath TextNodePath { get; set; } = "DialogueText";
    [Export] public NodePath PortraitNodePath { get; set; } = "NPCIcon";
    [Export] public NodePath ButtonNodePath { get; set; } = "Button";

    private RichTextLabel _textLabel;
    private TextureRect _portrait;
    private Button _closeButton;

    // Initialize the dialogue box elements when the node is ready, so that program knows about them
    public override void _Ready()
    {
        _textLabel = GetNodeOrNull<RichTextLabel>(TextNodePath);
        _portrait = GetNodeOrNull<TextureRect>(PortraitNodePath);
        _closeButton = GetNodeOrNull<Button>(ButtonNodePath);

        if (_closeButton != null)
        {
            _closeButton.Pressed += Close;
        }
    }

    // Configure the dialogue box with the given text, portrait, and position
    public void Configure(string text, Texture2D portrait = null, Vector2? position = null)
    {
        _textLabel ??= GetNodeOrNull<RichTextLabel>(TextNodePath);
        _portrait ??= GetNodeOrNull<TextureRect>(PortraitNodePath);

        if (_textLabel != null)
        {
            _textLabel.Text = text ?? "";
        }

        if (_portrait != null)
        {
            _portrait.Texture = portrait;
            _portrait.Visible = portrait != null;
        }

        if (position.HasValue)
        {
            Position = position.Value;
        }
    }

    // Show the dialogue box with the given text, portrait, and position
    public void Show(string text, Texture2D portrait = null, Vector2? position = null)
    {
        Configure(text, portrait, position);
        Visible = true;
    }

    // Close the dialogue box if it is visible
    public void Close()
    {
        if (!Visible)
        {
            return;
        }

        Visible = false;
    }

    // Handle unhandled input to close the dialogue box when the "Button" action is pressed
    public override void _UnhandledInput(InputEvent @event)
    {
        if (InputMap.HasAction("Button")
            && @event.IsActionPressed("Button"))
        {
            Close();
            GetViewport().SetInputAsHandled();
        }
    }
}
